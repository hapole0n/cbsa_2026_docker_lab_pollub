#!/usr/bin/env bash
# The laboratory in one place. `make help` lists the commands.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

# compose.yaml from the repository of the Greenbone documentation, fetched and not copied into this one
commit=81df26efe76d830b9654b4965c49f9ec705e0cd1
sha256=5b5117a7c200491de13bc7b79c97dc858c016c51017982d8f1de7ca077c1a868
upstream=lab/upstream/compose.yaml
lock=lab/greenbone.lock.yaml

targets() { docker compose -f lab/compose.yaml "$@"; }
greenbone() {
  local files=(-f "$upstream" -f lab/greenbone.yaml)
  if [ -f "$lock" ]; then files+=(-f "$lock"); fi
  docker compose "${files[@]}" "$@"
}
wordpress() { docker compose --env-file lab/.env -f lab/wordpress.yaml "$@"; }
# Linux has sha256sum, macOS has shasum
checksum() { if command -v sha256sum > /dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
secret() { od -An -N16 -tx1 /dev/urandom | tr -d ' \n'; }

# An older engine does not know the gateway mode isolated and may leave it out without a word.
need_engine() {
  local version
  version=$(docker version --format '{{.Server.Version}}') || return 1
  case "${version%%.*}" in
    '' | *[!0-9]* | [0-9] | 1[0-9] | 2[0-7])
      echo "Docker Engine $version: a target could reach services of this computer, 28 or newer is needed" >&2
      return 1
      ;;
  esac
}

# passwords for this computer only, the file is in .gitignore
make_env() {
  [ -f lab/.env ] && return
  (umask 077 && printf 'GVM_PASSWORD=%s\nWORDPRESS_DB_PASSWORD=%s\n' "$(secret)" "$(secret)" > lab/.env)
  echo "lab/.env written"
}

fetch() {
  if [ -f "$upstream" ] && echo "$sha256  $upstream" | checksum --check --status; then return; fi
  mkdir -p "$(dirname "$upstream")"
  curl -fsSL -o "$upstream.part" "https://raw.githubusercontent.com/greenbone/docs/$commit/src/_static/compose.yaml"
  if ! echo "$sha256  $upstream.part" | checksum --check --status; then
    rm -f "$upstream.part"
    echo "the file of Greenbone is not the expected one, stopped" >&2
    return 1
  fi
  mv "$upstream.part" "$upstream"
}

set_password() {
  # shellcheck disable=SC1091
  . lab/.env
  for _ in $(seq 60); do
    if greenbone exec -T -u gvmd gvmd gvmd --user=admin "--new-password=$GVM_PASSWORD" 2> /dev/null; then return; fi
    sleep 10
  done
  echo "gvmd did not answer within ten minutes, look at: make logs" >&2
  return 1
}

case "${1:-}" in
  env) make_env ;;
  fetch) fetch ;;
  up) need_engine && targets up -d --build --wait ;;
  view) need_engine && targets --profile view up -d --build --wait && echo "DVWA http://127.0.0.1:8081  Juice Shop http://127.0.0.1:3000" ;;
  scanner)
    make_env
    fetch
    greenbone up -d
    set_password
    echo "https://127.0.0.1 user admin, password in lab/.env. The first loading of the feeds took an hour and a half in December."
    ;;
  inventory)
    mkdir -p out
    targets exec -T probe nmap -sV -p- -oX - metasploitable > out/nmap.xml.part
    mv out/nmap.xml.part out/nmap.xml
    ;;
  scan)
    if [ ! -f lab/.env ]; then
      echo "there is no lab/.env, start the scanner first: make scanner" >&2
      exit 1
    fi
    set -a
    # shellcheck disable=SC1091
    . lab/.env
    set +a
    gvmreport scan --host "${2:-metasploitable}" --out "out/$(date +%Y-%m-%d_%H%M).xml"
    ;;
  wordpress) make_env && wordpress up -d --wait && echo "http://127.0.0.1:8080" ;;
  lock)
    # from now on `make scanner` starts exactly these images
    fetch
    docker compose -f "$upstream" -f lab/greenbone.yaml config --lock-image-digests > "$lock.part"
    mv "$lock.part" "$lock"
    ;;
  logs) greenbone logs --tail 50 gvmd ospd-openvas ;;
  down)
    if [ -f "$upstream" ]; then greenbone down; fi
    if [ -f lab/.env ]; then wordpress down; fi
    targets --profile view down
    ;;
  config)
    targets --profile view config --quiet
    WORDPRESS_DB_PASSWORD=x docker compose -f lab/wordpress.yaml config --quiet
    docker compose -f compose/compose.yaml config --quiet
    fetch
    greenbone config --quiet
    echo "all compose files are valid"
    ;;
  *)
    echo "usage: lab/lab.sh env|fetch|up|view|scanner|inventory|scan [target]|wordpress|lock|logs|down|config" >&2
    exit 2
    ;;
esac
