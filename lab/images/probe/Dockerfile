# nmap, netcat and socat, nothing else. The digest is the debian:12 that logi/u_debian.txt shows.
FROM debian:12@sha256:1d04200c2ece1d4d75a2a6f8e11ebce7d86a2ae28b34bb2c9cbb3ee9f4953e75
# hadolint ignore=DL3008
RUN apt-get update \
 && apt-get install -y --no-install-recommends nmap netcat-openbsd socat \
 && rm -rf /var/lib/apt/lists/*
CMD ["sleep", "infinity"]
