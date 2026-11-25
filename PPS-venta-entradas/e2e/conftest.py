import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    """Arranca la app (uvicorn) contra un SQLite temporal con datos de ejemplo."""
    tmp = tmp_path_factory.mktemp("e2e-data")
    db_path = tmp / "e2e.db"
    env = dict(os.environ)
    env["DATABASE_URL"] = f"sqlite:///{db_path}"
    env["PYTHONPATH"] = str(REPO)

    # Poblar datos de ejemplo antes de arrancar el servidor.
    seed = subprocess.run(
        [sys.executable, "seed.py"], cwd=REPO, env=env,
        capture_output=True, text=True,
    )
    assert seed.returncode == 0, f"seed.py falló:\n{seed.stderr}"

    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    server_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--host", "127.0.0.1", "--port", str(port)],
        cwd=REPO, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    try:
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(f"{base_url}/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except Exception:
                if server_proc.poll() is not None:
                    out = server_proc.stdout.read().decode(errors="replace")
                    raise RuntimeError(f"uvicorn murió al arrancar:\n{out[-3000:]}")
                time.sleep(0.5)
        else:
            raise RuntimeError("El servidor no respondió a /health a tiempo")
        yield base_url
    finally:
        server_proc.terminate()
        try:
            server_proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server_proc.kill()


@pytest.fixture(scope="session")
def base_url(server):
    """Fixture usado por pytest-playwright para las URLs relativas."""
    return server
