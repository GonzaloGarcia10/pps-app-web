#!/usr/bin/env python3
"""Pruebas de resistencia a ataques DDoS / abuso contra la API.

Verifica que la app se mantenga disponible (sin errores 5xx y con /health
respondiendo) bajo tres tipos de ataque:

1. Inundacion del login (brute force): rafaga sostenida de POST /login con
   credenciales invalidas.
2. Peticiones malformadas: bodies gigantes, path traversal, intentos de SQLi
   y metodos HTTP no permitidos.
3. Conexiones lentas (slowloris): sockets que gotean encabezados para
   saturar los workers.

Solo usa la libreria estandar. Uso:

    python3 stress/ddos_attack.py --url http://127.0.0.1:8000
    python3 stress/ddos_attack.py --url https://TU.onrender.com --duration 15
"""
import argparse
import concurrent.futures
import http.client
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter


def _split(url: str):
    p = urllib.parse.urlsplit(url)
    host = p.hostname
    port = p.port or (443 if p.scheme == "https" else 80)
    return p.scheme, host, port


def _get(url: str, timeout: float = 10) -> int:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def _raw(method: str, host: str, port: int, scheme: str, path: str,
         headers: dict, body: bytes = b"", timeout: float = 15) -> int:
    conn = http.client.HTTPSConnection(host, port, timeout=timeout) \
        if scheme == "https" else http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        conn.request(method, path, body=body, headers=headers)
        resp = conn.getresponse()
        resp.read()
        return resp.status
    finally:
        conn.close()


def check(name: str, cond: bool, detail: str = ""):
    mark = "OK " if cond else "FALLO"
    print(f"  [{mark}] {name}" + (f" — {detail}" if detail else ""))
    return cond


def login_flood(base: str, duration: int, workers: int):
    """Rafaga sostenida de logins invalidos; el server debe seguir vivo."""
    stop = time.monotonic() + duration
    results: Counter = Counter()

    def worker():
        while time.monotonic() < stop:
            req = urllib.request.Request(
                f"{base}/api/v1/auth/login",
                data=b"username=atacante&password=falso",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=10) as r:
                    results[r.status] += 1
            except urllib.error.HTTPError as e:
                results[e.code] += 1
            except Exception:
                results["error"] += 1

    start = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(worker) for _ in range(workers)]
        for f in futs:
            f.result()
    elapsed = time.monotonic() - start
    total = sum(results.values())
    fives = sum(v for k, v in results.items() if isinstance(k, int) and k >= 500)
    rps = total / elapsed if elapsed > 0 else 0
    print(f"    {total} peticiones en {elapsed:.1f}s (~{rps:.0f} req/s), "
          f"codigos: {dict(results)}")
    return check("login flood: sin errores 5xx", fives == 0,
                 f"{fives} respuestas >=500") and \
           check("login flood: app sigue sana", _get(f"{base}/health") == 200)


def malformed(base: str):
    scheme, host, port = _split(base)
    ok = True

    # 1) Body gigante (5 MB) en el login.
    body = b"x" * (5 * 1024 * 1024)
    code = _raw("POST", host, port, scheme, "/api/v1/auth/login",
                {"Content-Type": "application/x-www-form-urlencoded"}, body)
    ok &= check("body de 5MB no produce 5xx", code < 500, f"status {code}")

    # 2) Path traversal.
    code = _raw("GET", host, port, scheme, "/../../../etc/passwd", {"Host": host})
    ok &= check("path traversal bloqueado", code in (400, 404), f"status {code}")

    # 3) Metodo HTTP no permitido.
    code = _raw("DELETE", host, port, scheme, "/api/v1/events/", {"Host": host})
    ok &= check("metodo no permitido responde 405", code == 405, f"status {code}")

    # 4) Intento de SQLi en el login (querys parametrizadas -> 401, no 5xx).
    sqli = urllib.parse.urlencode(
        {"username": "admin' OR '1'='1", "password": "x' OR '1'='1 --"}
    ).encode()
    code = _raw("POST", host, port, scheme, "/api/v1/auth/login",
                {"Content-Type": "application/x-www-form-urlencoded"}, sqli)
    ok &= check("SQLi en login responde 401 (no 5xx)", code == 401, f"status {code}")

    # 5) Content-Type invalido.
    code = _raw("POST", host, port, scheme, "/api/v1/auth/login",
                {"Content-Type": "text/plain"}, b"esto no es un form")
    ok &= check("content-type invalido no produce 5xx", code < 500, f"status {code}")

    # 6) La app sigue intacta: events responde y trae datos.
    try:
        with urllib.request.urlopen(f"{base}/api/v1/events/", timeout=10) as r:
            payload = r.read()
            data = __import__("json").loads(payload)
            alive = r.status == 200 and isinstance(data, list)
    except Exception as e:
        alive, payload = False, str(e)
    ok &= check("app sigue operativa tras el abuso", alive)
    return ok


def slowloris(base: str, conns: int, seconds: int):
    """Conexiones lentas que gotean encabezados; el server debe sobrevivir."""
    scheme, host, port = _split(base)
    socks = []
    for _ in range(conns):
        try:
            s = socket.create_connection((host, port), timeout=5)
            s.sendall(f"GET / HTTP/1.1\r\nHost: {host}\r\n".encode())
            s.settimeout(None)
            socks.append(s)
        except OSError:
            pass
    print(f"    manteniendo {len(socks)} conexiones lentas {seconds}s...")
    time.sleep(seconds)
    for s in socks:
        try:
            s.close()
        except OSError:
            pass

    healthy = _get(f"{base}/health") == 200
    ok = check("health responde tras el slowloris", healthy)
    for i in range(3):
        code = _get(f"{base}/api/v1/events/")
        if code != 200:
            ok = False
            break
    ok &= check("API sigue sirviendo datos", code == 200, f"status {code}")
    return ok


def main():
    ap = argparse.ArgumentParser(description="Pruebas anti-DDoS de la API")
    ap.add_argument("--url", default="http://127.0.0.1:8000",
                    help="URL base del servicio (local o producción)")
    ap.add_argument("--duration", type=int, default=10,
                    help="duracion en segundos de la inundacion del login")
    ap.add_argument("--workers", type=int, default=64,
                    help="conexiones concurrentes en la inundacion")
    ap.add_argument("--conns", type=int, default=50,
                    help="cantidad de conexiones lentas (slowloris)")
    args = ap.parse_args()

    base = args.url.rstrip("/")
    print(f"== Objetivo: {base}\n")
    if _get(f"{base}/health") != 200:
        print("ERROR: la app no responde en /health. ¿Está corriendo el servicio?")
        raise SystemExit(2)

    results = []
    print("[1/3] Inundacion del login (brute force)")
    results.append(login_flood(base, args.duration, args.workers))
    print("\n[2/3] Peticiones malformadas")
    results.append(malformed(base))
    print("\n[3/3] Conexiones lentas (slowloris)")
    results.append(slowloris(base, args.conns, 6))

    if all(results):
        print("\n== TODAS LAS PRUEBAS PASARON: la app resistio los ataques ==")
        raise SystemExit(0)
    print("\n== HUBO FALLOS: revisar las marcadas como FALLO ==")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
