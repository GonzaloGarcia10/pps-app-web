#!/usr/bin/env bash
# Orquesta los test de estrés de la app.
#
# Uso:
#   ./stress/run_stress.sh                                # local: arranca la app en :8000 si no corre
#   ./stress/run_stress.sh http://127.0.0.1:8000 20 60 5  # [URL] [usuarios] [duracion_s] [spawn/s]
#   ./stress/run_stress.sh https://TU.onrender.com 5 60 1 # contra producción (corto en plan free)
set -euo pipefail

URL="${1:-http://127.0.0.1:8000}"
USERS="${2:-20}"
DURATION="${3:-60}"
RATE="${4:-5}"

cd "$(dirname "$0")/.."

if ! python3 -c "import locust" >/dev/null 2>&1; then
    echo "Locust no está instalado. Ejecutá: python3 -m pip install -r stress/requirements.txt" >&2
    exit 1
fi

SERVER_PID=""
cleanup() {
    if [ -n "$SERVER_PID" ]; then
        kill "$SERVER_PID" >/dev/null 2>&1 || true
        rm -f ./stress_events.db
    fi
}
trap cleanup EXIT

if [[ "$URL" == *"127.0.0.1"* || "$URL" == *"localhost"* ]]; then
    if ! curl -sf "$URL/health" >/dev/null 2>&1; then
        echo ">> Arrancando servidor local en $URL (SQLite temporal + seed)..."
        DATABASE_URL="sqlite:///./stress_events.db" \
            python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
        SERVER_PID=$!
        for _ in $(seq 1 30); do
            curl -sf "$URL/health" >/dev/null 2>&1 && break
            sleep 1
        done
        python3 seed.py
    else
        echo ">> Reutilizando el servidor que ya corre en $URL"
    fi
fi

echo ">> Locust: $USERS usuarios, ${DURATION}s, spawn $RATE/s → $URL"
python3 -m locust --headless -f stress/locustfile.py \
    --host "$URL" -u "$USERS" -r "$RATE" -t "${DURATION}s" \
    --only-summary

echo ">> Pruebas anti-DDoS → $URL"
python3 stress/ddos_attack.py --url "$URL"
