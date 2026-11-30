#!/usr/bin/env bash
set -Eeuo pipefail

IMAGE="${1:-}"
CONTAINER_NAME="api-session-10"
PREVIOUS_NAME="${CONTAINER_NAME}-previous"
PORT="${PORT:-8000}"

if [[ ! "$IMAGE" =~ ^ghcr\.io/.+@sha256:[0-9a-f]{64}$ ]]; then
    echo "Usage: $0 ghcr.io/owner/image@sha256:<64-character-digest>" >&2
    exit 2
fi

docker pull "$IMAGE"

wait_for_health() {
    local attempts=30
    for ((attempt = 1; attempt <= attempts; attempt++)); do
        if docker exec "$CONTAINER_NAME" python -c \
            "from urllib.request import urlopen; response = urlopen('http://127.0.0.1:8000/healthz', timeout=2); assert response.status == 200" \
            >/dev/null 2>&1; then
            return 0
        fi
        sleep 2
    done
    return 1
}

restore_previous() {
    echo "Deployment failed; restoring the previous container." >&2
    docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true
    if docker container inspect "$PREVIOUS_NAME" >/dev/null 2>&1; then
        docker rename "$PREVIOUS_NAME" "$CONTAINER_NAME"
        docker start "$CONTAINER_NAME"
        if ! wait_for_health; then
            echo "Rollback container did not become healthy." >&2
            return 1
        fi
    else
        echo "No previous container is available to restore." >&2
        return 1
    fi
}

if docker container inspect "$PREVIOUS_NAME" >/dev/null 2>&1; then
    docker rm -f "$PREVIOUS_NAME" >/dev/null
fi

if docker container inspect "$CONTAINER_NAME" >/dev/null 2>&1; then
    docker stop "$CONTAINER_NAME" >/dev/null
    docker rename "$CONTAINER_NAME" "$PREVIOUS_NAME"
fi

if ! docker run -d \
    --name "$CONTAINER_NAME" \
    --restart unless-stopped \
    --publish "${PORT}:8000" \
    "$IMAGE"; then
    restore_previous
    exit 1
fi

if ! wait_for_health; then
    restore_previous
    exit 1
fi

docker rm -f "$PREVIOUS_NAME" >/dev/null 2>&1 || true
echo "Deployment succeeded: $IMAGE"
