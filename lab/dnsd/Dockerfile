FROM debian:12-slim

# A tiny static DNS server for the in-LAN DNS-spoofing scenario. iproute2 is
# only here so the lab can flush this host's ARP cache between runs, like the
# other dummy hosts.
RUN apt-get update && apt-get install -y --no-install-recommends \
        dnsmasq \
        iproute2 \
    && rm -rf /var/lib/apt/lists/*

COPY dnsmasq.conf /etc/dnsmasq.conf

# -k keeps dnsmasq in the foreground so it is the container's main process.
CMD ["dnsmasq", "-k", "--conf-file=/etc/dnsmasq.conf"]
