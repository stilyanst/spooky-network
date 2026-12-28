FROM debian:12-slim

# A minimal dual-homed router for the out-of-LAN DNS-spoofing demo. It bridges
# the two INTERNAL segments (labnet <-> wan) at layer 3; forwarding itself is
# enabled with net.ipv4.ip_forward=1 in docker-compose.yml. iproute2 is only so
# the lab can add the cross-segment routes and inspect state. There is
# deliberately no NAT and no route to any real network.
RUN apt-get update && apt-get install -y --no-install-recommends \
        iproute2 \
    && rm -rf /var/lib/apt/lists/*

CMD ["sleep", "infinity"]
