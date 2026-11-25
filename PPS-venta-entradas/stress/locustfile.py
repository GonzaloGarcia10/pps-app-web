"""Test de estrés de la API de venta de entradas con Locust.

Simula tres perfiles de usuarios concurrentes:
- BrowseUser:  navega home, lista eventos, ve detalles y butacas.
- AuthUser:    registro, login, /me y refresh.
- PurchaseUser: compra butacas (manejando conflictos) y consulta sus tickets.

Uso (local, 20 usuarios, 60 s, 5 usuarios/s):
    locust -f stress/locustfile.py --headless -u 20 -r 5 -t 60s \
        --host http://127.0.0.1:8000

Uso (producción — duraciones cortas en plan free):
    locust -f stress/locustfile.py --headless -u 5 -r 1 -t 60s \
        --host https://TU-SERVICIO.onrender.com
"""
import random
import time

from locust import FastHttpUser, between, task


class _BaseUser(FastHttpUser):
    abstract = True

    def on_start(self):
        self._events = []
        self.username = None

    def _random_event_id(self):
        if not self._events:
            r = self.client.get("/api/v1/events/", name="GET /api/v1/events/ (caché)")
            if r.status_code == 200:
                self._events = [e["id"] for e in r.json() if e.get("is_active") != 0]
        return random.choice(self._events) if self._events else None

    def _password(self) -> str:
        return f"stress_{self.username}"

    def _register(self) -> bool:
        uname = f"stress_{int(time.time())}_{random.randint(1000, 9999)}"
        r = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": f"{uname}@e2e-stress.dev",
                "username": uname,
                "full_name": "Usuario Estrés",
                "password": f"stress_{uname}",
            },
            name="POST /api/v1/auth/register",
        )
        if r.status_code != 201:
            return False
        self.username = uname
        return True

    def _ensure_login(self) -> bool:
        if self.username is None and not self._register():
            return False
        r = self.client.post(
            "/api/v1/auth/login",
            data={"username": self.username, "password": self._password()},
            name="POST /api/v1/auth/login",
        )
        if r.status_code != 200:
            return False
        return True


class BrowseUser(_BaseUser):
    """Usuarios que solo navegan (mayoria del trafico real)."""

    weight = 5
    wait_time = between(1, 3)

    @task
    def home(self):
        self.client.get("/", name="GET / (home)")

    @task(3)
    def list_events(self):
        self.client.get("/api/v1/events/", name="GET /api/v1/events/")

    @task(2)
    def event_detail(self):
        ev = self._random_event_id()
        if ev is not None:
            self.client.get(f"/api/v1/events/{ev}", name="GET /api/v1/events/{{id}}")

    @task(2)
    def seats(self):
        ev = self._random_event_id()
        if ev is not None:
            self.client.get(
                f"/api/v1/seats/?event_id={ev}&limit=100",
                name="GET /api/v1/seats/",
            )


class AuthUser(_BaseUser):
    """Usuarios que se registran / inician sesion."""

    weight = 2
    wait_time = between(2, 5)

    @task
    def auth_cycle(self):
        if not self._ensure_login():
            return
        self.client.get("/api/v1/auth/me", name="GET /api/v1/auth/me")
        self.client.post("/api/v1/auth/refresh", name="POST /api/v1/auth/refresh")


class PurchaseUser(_BaseUser):
    """Usuarios que compran entradas (con manejo de butaca en disputa)."""

    weight = 3
    wait_time = between(1, 2)

    def on_start(self):
        super().on_start()
        self._seat_pool = []
        self._event_id = None

    def _stock_seats(self):
        if self._seat_pool:
            return
        ev = self._random_event_id()
        if ev is None:
            return
        self._event_id = ev
        r = self.client.get(
            f"/api/v1/seats/event/{ev}/available",
            name="GET /api/v1/seats/event/{{id}}/available",
        )
        if r.status_code == 200:
            self._seat_pool = [s["id"] for s in r.json()]

    @task
    def purchase_flow(self):
        if not self._ensure_login():
            return
        for _ in range(3):
            self._stock_seats()
            if not self._seat_pool:
                return
            seat_id = random.choice(self._seat_pool)
            r = self.client.post(
                "/api/v1/tickets/purchase",
                json={"seat_id": seat_id},
                name="POST /api/v1/tickets/purchase",
            )
            if r.status_code == 201:
                self._seat_pool.remove(seat_id)
                ticket = r.json()
                self.client.get(
                    "/api/v1/tickets/my-tickets",
                    name="GET /api/v1/tickets/my-tickets",
                )
                self.client.put(
                    f"/api/v1/tickets/{ticket['id']}/confirm",
                    name="PUT /api/v1/tickets/{{id}}/confirm",
                )
                return
            if r.status_code == 400:
                # Butaca que gano otro usuario; probar otra.
                if seat_id in self._seat_pool:
                    self._seat_pool.remove(seat_id)
                continue
            self.client.fail(
                "POST /api/v1/tickets/purchase",
                RuntimeError(f"purchase devolvio {r.status_code}"),
            )
            return
