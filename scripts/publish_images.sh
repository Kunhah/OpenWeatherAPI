#!/usr/bin/env bash
# Builda a imagem da API e publica no Docker Hub; a VPS puxa de lá para o deploy.
#
# Uso:
#   docker login                       # uma vez, com o usuário do Docker Hub
#   ./scripts/publish_images.sh
#
# Variáveis opcionais:
#   IMAGE=docker.io/kunhah/openweather-api   repositório no Docker Hub
#   IMAGE_TAG=<data>-<commit>                tag da versão (padrão: gerada)
#   PLATFORM=linux/amd64                     arquitetura da VPS
#   PUSH_LATEST=1                            0 = não move a tag :latest
#   NO_CACHE=0                               1 = build do zero
#   ALLOW_DIRTY=0                            1 = publica mesmo com alterações não commitadas
set -euo pipefail

IMAGE=${IMAGE:-docker.io/kunhah/openweather-api}
PLATFORM=${PLATFORM:-linux/amd64}
PUSH_LATEST=${PUSH_LATEST:-1}
NO_CACHE=${NO_CACHE:-0}
ALLOW_DIRTY=${ALLOW_DIRTY:-0}

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

die() {
  echo "ERRO: $*" >&2
  exit 1
}

# --- Verificações ---------------------------------------------------------

docker info >/dev/null 2>&1 \
  || die "Docker não está rodando (sudo systemctl start docker)."
docker buildx version >/dev/null 2>&1 \
  || die "Docker Buildx não encontrado (instale o plugin docker-buildx)."

# A tag leva o hash do commit: só faz sentido se a imagem for igual ao commit.
if [[ "$ALLOW_DIRTY" != "1" ]] \
  && [[ -n "$(git status --porcelain -- app Dockerfile requirements.txt)" ]]; then
  die "Há alterações não commitadas em app/, Dockerfile ou requirements.txt.
Faça o commit antes de publicar (ou rode com ALLOW_DIRTY=1)."
fi

git_sha="$(git rev-parse --short=8 HEAD 2>/dev/null || echo "nogit")"
git_branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "nogit")"
IMAGE_TAG=${IMAGE_TAG:-"$(date -u +%Y%m%d-%H%M%S)-${git_sha}"}

tags=(--tag "${IMAGE}:${IMAGE_TAG}")
[[ "$PUSH_LATEST" == "1" ]] && tags+=(--tag "${IMAGE}:latest")

build_args=()
[[ "$NO_CACHE" == "1" ]] && build_args+=(--no-cache)

# --- Build e push ---------------------------------------------------------

echo "Imagem    : ${IMAGE}"
echo "Tag       : ${IMAGE_TAG}$([[ "$PUSH_LATEST" == "1" ]] && echo " + latest")"
echo "Plataforma: ${PLATFORM}"
echo "Commit    : ${git_sha} (${git_branch})"
echo

# --push envia direto ao registry; os labels OCI registram a origem da imagem.
docker buildx build \
  --platform "$PLATFORM" \
  "${tags[@]}" \
  "${build_args[@]}" \
  --label "org.opencontainers.image.revision=${git_sha}" \
  --label "org.opencontainers.image.created=$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --label "org.opencontainers.image.title=openweather-api" \
  --push \
  . \
  || die "Falha no build ou no push. Você rodou 'docker login'?"

echo
echo "Publicado: ${IMAGE}:${IMAGE_TAG}"
echo
echo "Deploy na VPS (na pasta com o docker-compose.yml e o .env):"
echo "  API_IMAGE=${IMAGE}:${IMAGE_TAG} docker compose pull api"
echo "  API_IMAGE=${IMAGE}:${IMAGE_TAG} docker compose up -d --no-build"
