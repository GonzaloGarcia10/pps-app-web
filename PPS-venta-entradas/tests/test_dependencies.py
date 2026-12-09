"""Test de dependencias — análisis de dependencias de la aplicación.

Verifica que el entorno de ejecución cumpla las reglas de seguridad de
dependencias definidas en el trabajo:

1. Todas las librerías necesarias para que la app funcione están instaladas.
2. Las librerías con vulnerabilidades conocidas fueron RETIRADAS
   (python-jose → PyJWT, por PYSEC-2026-4298 y PYSEC-2026-1325).
3. Las versiones instaladas cumplen los mínimos de seguridad.

Este test corre dentro de `pytest tests/` (job backend del CI) y también
localmente. La auditoría de vulnerabilidades completa (pip-audit + npm
audit) vive en el job `dependencies` de GitHub Actions.
"""
import importlib.util

from packaging.version import Version

# Librerías que la app necesita en runtime (mapeo módulo → requisito).
REQUIRED_MODULES = [
    "fastapi",
    "uvicorn",
    "sqlalchemy",
    "pydantic",
    "pydantic_settings",
    "jwt",              # PyJWT (reemplazó a python-jose)
    "passlib",
    "multipart",
    "alembic",
    "httpx",
    "email_validator",
    "dotenv",
    "jinja2",
]

# Librerías con vulnerabilidades conocidas que NO deben estar instaladas.
# (python-jose: PYSEC-2026-4298; ecdsa: PYSEC-2026-1325 — sin fix disponible,
#  por eso se retiraron del proyecto.)
BANNED_MODULES = ["jose", "ecdsa"]

# Versiones mínimas de seguridad por librería crítica.
MIN_VERSIONS = {
    "jwt": "2.10.1",       # PyJWT >= 2.10.1 (corrige CVE-2024-53861)
    "sqlalchemy": "2.0.30",
    "fastapi": "0.115.0",
    "pydantic": "2.9.0",
}


def test_dependencias_requeridas_instaladas():
    """Todas las librerías de runtime están presentes en el entorno."""
    faltantes = [m for m in REQUIRED_MODULES if importlib.util.find_spec(m) is None]
    assert not faltantes, f"Faltan dependencias de runtime: {faltantes}"


def test_librerias_vulnerables_retiradas():
    """python-jose y ecdsa (vulnerables) no están instaladas."""
    presentes = [m for m in BANNED_MODULES if importlib.util.find_spec(m) is not None]
    assert not presentes, (
        f"Librerías con vulnerabilidades conocidas instaladas: {presentes}. "
        "Revisar requirements.txt y correr pip-audit."
    )


def test_versiones_minimas_de_seguridad():
    """Las librerías críticas cumplen su versión mínima segura."""
    import fastapi
    import jwt
    import pydantic
    import sqlalchemy

    modulos = {
        "jwt": jwt.__version__,
        "sqlalchemy": sqlalchemy.__version__,
        "fastapi": fastapi.__version__,
        "pydantic": pydantic.VERSION,
    }
    for nombre, minima in MIN_VERSIONS.items():
        instalada = modulos[nombre]
        assert Version(instalada) >= Version(minima), (
            f"{nombre} {instalada} < mínimo de seguridad {minima}"
        )


def test_algoritmo_jwt_seguro():
    """El algoritmo de firma JWT está configurado (HS256, simétrico)."""
    from app.core.config import settings

    assert settings.ALGORITHM == "HS256"


def test_roundtrip_jwt_con_pyjwt():
    """El flujo de firma/verificación JWT funciona con PyJWT."""
    from app.core.security import create_access_token, decode_access_token

    token = create_access_token({"sub": "usuario-test"})
    assert decode_access_token(token) == "usuario-test"
    # Un token manipulado no debe validarse
    assert decode_access_token(token + "x") is None
