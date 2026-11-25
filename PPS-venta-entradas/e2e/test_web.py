"""Tests funcionales (e2e) de la app web con Playwright.

Cubren el flujo completo de la interfaz server-rendered (Jinja2 + JS):
home, filtros, registro, login, detalle de evento, compra de butacas,
mis entradas, panel de administración y logout.

Requisitos:
    pip install -r e2e/requirements.txt
    playwright install chromium

Ejecución:
    pytest e2e -v
"""
import re
import uuid

import pytest
from playwright.sync_api import expect, Page


def unique_suffix() -> str:
    return uuid.uuid4().hex[:8]


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
def test_home_shows_seeded_events(page: Page):
    page.goto("/")
    expect(page.locator(".hero h1")).to_be_visible()
    # El listado de eventos se carga vía JS desde /api/v1/events/
    expect(page.locator("#eventsList .event-card").first).to_be_visible(timeout=15000)
    expect(page.locator("#eventsList .event-card")).to_have_count(23)


def test_home_filters_by_type(page: Page):
    page.goto("/")
    expect(page.locator("#eventsList .event-card").first).to_be_visible(timeout=15000)
    page.locator("#filterBar .filter-chip[data-type='teatro']").click()
    expect(page.locator("#eventsList .event-card").first).to_be_visible(timeout=5000)
    # Todos los cards visibles deben tener el badge "teatro"
    expect(page.locator("#eventsList .event-card .event-type-badge")).to_have_count(4)
    for badge in page.locator("#eventsList .event-card .event-type-badge").all():
        expect(badge).to_have_text("teatro")


def test_home_navigation_links(page: Page):
    page.goto("/")
    expect(page.locator(".navbar-brand")).to_have_text(re.compile("Entradas"))
    page.locator(".navbar-brand").click()
    expect(page).to_have_url(re.compile(r"/$"))


# ---------------------------------------------------------------------------
# Registro y login
# ---------------------------------------------------------------------------
def test_register_new_user_and_login(page: Page):
    suffix = unique_suffix()
    username = f"e2e_{suffix}"
    email = f"e2e_{suffix}@example.com"

    page.goto("/register")
    expect(page.locator("#registerForm")).to_be_visible()
    page.fill("#email", email)
    page.fill("#username", username)
    page.fill("#full_name", "Usuario E2E")
    page.fill("#password", "pass1234")
    page.locator("#registerForm button[type='submit']").click()
    expect(page.locator("#registerMsg .alert-success")).to_be_visible(timeout=10000)
    # Después del registro redirige a /login
    expect(page).to_have_url(re.compile(r"/login"), timeout=15000)

    # Login con la cuenta recién creada
    page.fill("#username", username)
    page.fill("#password", "pass1234")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#loginMsg .alert-success")).to_be_visible(timeout=10000)
    # Login exitoso redirige a la home
    expect(page).to_have_url(re.compile(r"/$"), timeout=15000)
    expect(page.locator("#userName")).to_have_text("Usuario E2E")


def test_register_rejects_duplicate_email(page: Page):
    page.goto("/register")
    page.fill("#email", "admin@example.com")
    page.fill("#username", f"dup_{unique_suffix()}")
    page.fill("#password", "pass1234")
    page.locator("#registerForm button[type='submit']").click()
    expect(page.locator("#registerMsg .alert-danger")).to_contain_text(
        "Email already registered", timeout=10000
    )


def test_login_with_wrong_password_shows_error(page: Page):
    page.goto("/login")
    page.fill("#username", "admin")
    page.fill("#password", "password-falso")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#loginMsg .alert-danger")).to_contain_text(
        "Incorrect username or password", timeout=10000
    )
    # El usuario NO queda autenticado
    expect(page).to_have_url(re.compile(r"/login"))


def test_logout(page: Page):
    page.goto("/login")
    page.fill("#username", "admin")
    page.fill("#password", "admin123")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#logoutNav")).to_be_visible(timeout=15000)

    page.locator("#logoutNav button").click()
    expect(page).to_have_url(re.compile(r"/$"), timeout=15000)
    expect(page.locator("#loginNav")).to_be_visible(timeout=5000)


# ---------------------------------------------------------------------------
# Rutas protegidas
# ---------------------------------------------------------------------------
def test_my_tickets_requires_login(page: Page):
    page.goto("/my-tickets")
    expect(page).to_have_url(re.compile(r"/login\?next=/my-tickets"), timeout=10000)


def test_admin_requires_admin_role(page: Page):
    # Usuario común: login ok pero /admin lo redirige a home
    page.goto("/login")
    page.fill("#username", "cliente")
    page.fill("#password", "cliente123")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#ticketsNav")).to_be_visible(timeout=15000)
    expect(page.locator("#adminNav")).not_to_be_visible()

    page.goto("/admin")
    expect(page).to_have_url(re.compile(r"/$"), timeout=10000)


def test_admin_page_visible_for_admin(page: Page):
    page.goto("/login")
    page.fill("#username", "admin")
    page.fill("#password", "admin123")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#adminNav")).to_be_visible(timeout=15000)

    page.locator("#adminNav a").click()
    expect(page).to_have_url(re.compile(r"/admin"), timeout=10000)
    expect(page.locator("h2.section-title")).to_have_text("Panel de Administración")
    expect(page.locator("#venuesList strong").first).to_be_visible(timeout=10000)


# ---------------------------------------------------------------------------
# Detalle de evento y compra
# ---------------------------------------------------------------------------
def test_event_page_shows_seats(page: Page):
    page.goto("/")
    expect(page.locator("#eventsList .event-card").first).to_be_visible(timeout=15000)
    # Primer evento (id 1): Hamlet
    page.goto("/events/1")
    expect(page.locator("#eventDetail .event-card h2")).to_have_text("Hamlet")
    expect(page.locator("#seatsList .seat-btn").first).to_be_visible(timeout=15000)
    # El seed carga 120 asientos por evento
    expect(page.locator("#seatsList .seat-btn")).to_have_count(120)


def test_purchase_ticket_and_show_in_my_tickets(page: Page):
    # 1) Login como cliente
    page.goto("/login")
    page.fill("#username", "cliente")
    page.fill("#password", "cliente123")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#ticketsNav")).to_be_visible(timeout=15000)

    # 2) Ir a un evento y comprar una butaca disponible
    page.goto("/events/1")
    expect(page.locator("#seatsList .seat-btn").first).to_be_visible(timeout=15000)
    page.locator("#seatsList .seat-btn:not([disabled])").first.click()
    expect(page.locator("#seatMsg .alert-success")).to_contain_text("Compra exitosa", timeout=15000)
    # La butaca comprada queda deshabilitada
    expect(page.locator("#seatsList .seat-btn").first).to_be_disabled(timeout=10000)

    # 3) La entrada aparece en Mis Entradas
    page.goto("/my-tickets")
    expect(page.locator("#ticketsList .ticket-card").first).to_be_visible(timeout=15000)
    expect(page.locator("#ticketsList .ticket-card .ticket-code").first).to_be_visible()


def test_purchase_requires_login(page: Page):
    page.goto("/events/1")
    expect(page.locator("#seatsList .seat-btn").first).to_be_visible(timeout=15000)
    page.locator("#seatsList .seat-btn:not([disabled])").first.click()
    expect(page.locator("#seatMsg .alert-warning")).to_contain_text("iniciar sesión", timeout=15000)


def test_cancel_ticket_frees_seat(page: Page):
    # Compra
    page.goto("/login")
    page.fill("#username", "gestor")
    page.fill("#password", "gestor123")
    page.locator("#loginForm button[type='submit']").click()
    expect(page.locator("#ticketsNav")).to_be_visible(timeout=15000)

    page.goto("/events/2")
    expect(page.locator("#seatsList .seat-btn").first).to_be_visible(timeout=15000)
    page.locator("#seatsList .seat-btn:not([disabled])").first.click()
    expect(page.locator("#seatMsg .alert-success")).to_contain_text("Compra exitosa", timeout=15000)

    # Cancela la entrada
    page.goto("/my-tickets")
    page.on("dialog", lambda d: d.accept())
    page.locator("#ticketsList .ticket-card button:has-text('Cancelar')").first.click()
    expect(page.locator("#ticketsList .ticket-card .status-badge").first).to_contain_text(
        "Cancelado", timeout=15000
    )

    # La butaca vuelve a estar disponible
    page.goto("/events/2")
    expect(page.locator("#seatsList .seat-btn").first).to_be_visible(timeout=15000)
    page.locator("#seatsList .seat-btn:not([disabled])").first.click()
    expect(page.locator("#seatMsg .alert-success")).to_contain_text("Compra exitosa", timeout=15000)
