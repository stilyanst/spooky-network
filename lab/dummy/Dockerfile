FROM python:3.12-slim

# Tooling so we can inspect the attack from inside the dummy hosts:
#   iproute2      -> `ip neigh` (the ARP/neighbour cache)
#   net-tools     -> `arp -n`
#   iputils-ping  -> warm the cache / show connectivity loss
#   tcpdump       -> optional: watch the forged replies arrive
#   dnsutils      -> `dig` for the DNS-spoofing demo (observe the forged answer)
RUN apt-get update && apt-get install -y --no-install-recommends \
        iproute2 \
        net-tools \
        iputils-ping \
        tcpdump \
        curl \
        dnsutils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv
