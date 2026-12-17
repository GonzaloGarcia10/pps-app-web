"""Tests del flujo de autenticación móvil (Bearer) de la versión Capacitor.

Cubren los endpoints /auth/token y /auth/token/refresh, y verifican que el
flujo web por cookies (HttpOnly) sigue intacto y no expone el refresh token.
"""
from fastapi.testclient import TestClient

FORM_HEADERS = {"Content-Type": "application/x-www-form-urlencoded"}


def _register(client: TestClient, username: str = "mobileuser", password: str = "test123"):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{username}@example.com",
            "username": username,
            "password": password,
            "full_name": "Mobile User",
        },
    )


def _mobile_login(client: TestClient, username: str = "mobileuser", password: str = "test123"):
    return client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
        headers=FORM_HEADERS,
    )


def test_mobile_login_returns_both_tokens_without_cookies(client: TestClient):
    _register(client)
    response = _mobile_login(client)
    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]
    assert data["refresh_token"]
    # El flujo móvil NO usa cookies (a diferencia del flujo web)
    assert "set-cookie" not in response.headers


def test_mobile_login_wrong_password(client: TestClient):
    _register(client)
    response = _mobile_login(client, password="wrong-password")
    assert response.status_code == 401


def test_mobile_access_token_works_on_protected_endpoint(client: TestClient):
    _register(client)
    tokens = _mobile_login(client).json()
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert response.status_code == 200
    assert response.json()["username"] == "mobileuser"


def test_mobile_refresh_rotates_tokens(client: TestClient):
    _register(client)
    tokens = _mobile_login(client).json()
    response = client.post(
        "/api/v1/auth/token/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
    assert data["refresh_token"]
    # El access token recién emitido funciona
    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me.status_code == 200


def test_mobile_refresh_rejects_invalid_token(client: TestClient):
    response = client.post(
        "/api/v1/auth/token/refresh",
        json={"refresh_token": "token-invalido-cualquiera"},
    )
    assert response.status_code == 401


def test_web_login_flow_unchanged_and_does_not_expose_refresh_token(client: TestClient):
    """Regresión: el login web debe seguir usando cookies HttpOnly y el
    cuerpo de la respuesta no debe incluir el refresh token."""
    _register(client, username="webuser")
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "webuser", "password": "test123"},
        headers=FORM_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert "refresh_token" not in data
    # El flujo web establece cookies (access + refresh)
    set_cookie = response.headers.get("set-cookie", "")
    assert "access_token=" in set_cookie
    assert "refresh_token=" in set_cookie