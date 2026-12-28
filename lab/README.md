# ARP lab — isolated test network for the Spooky Network tool

A self-contained Docker lab for safely demonstrating `discover` and
`arp_poisoning` **without ever touching your physical LAN**.

## Why this is safe

- The tool runs on `labnet`, a user-defined bridge marked **`internal: true`**.
  That bridge is a real layer-2 segment the containers share, but it has **no
  route off the host** — forged ARP traffic stays inside Docker.
- The attacker is **never** run with `--network host` (which the project's
  top-level README suggests, and which *would* hit your real router). Use the
  commands here instead.

## Topology

```
labnet 172.30.0.0/24  (internal bridge, gateway 172.30.0.1)
  ├─ server       172.30.0.10   python http.server   (impersonated host)
  ├─ victim       172.30.0.20   (ARP cache we poison)
  ├─ host-a       172.30.0.30   filler for discovery
  ├─ host-b       172.30.0.40   filler for discovery
  ├─ dns-server   172.30.0.53   dnsmasq  (in-LAN DNS-spoof demo: the host we impersonate)
  ├─ attacker     172.30.0.100  the tool (NET_RAW/NET_ADMIN, started on demand)
  └─ gateway      172.30.0.254  router to `wan`  (out-of-LAN DNS-spoof demo)
                       │
wan 172.31.0.0/24  (second internal bridge, gateway 172.31.0.1)
  ├─ gateway      172.31.0.254   same router, its wan-side interface (ip_forward=1)
  └─ upstream-dns 172.31.0.53    dnsmasq  (the OFF-segment DNS server)
```

`wan` is a **second** `internal: true` bridge. The `gateway` container is the
only thing on both segments and merely routes between them — neither segment has
a route to the host or the internet, so the isolation guarantee is unchanged.

## Quick start

The runner is `./demo <attack> <action>`. There are two attacks, `arp` and `dns`:

```bash
cd lab
./demo arp single   # SINGLE target: poison the server, impersonating a user
./demo arp many     # MANY targets:  poison all users, impersonating the server
./demo arp up       # just build + start the dummy hosts
./demo arp down     # tear it all down (removes the network too)

./demo dns inlan    # IN-LAN  DNS spoof: impersonate the on-segment DNS server
./demo dns outlan   # OUT-of-LAN DNS spoof: impersonate the gateway to an off-segment DNS server
./demo dns up       # just build + start the in-LAN DNS server + the victim
./demo dns up-out   # just build + start the router + off-segment DNS server + the victim
./demo dns down     # tear it all down
```

### Adding more attacks later

`./demo` auto-discovers attacks. To add one (e.g. a DNS-spoof demo), drop
`attacks/dns.sh` defining a `run <action>` function (use the helpers in
`lib.sh`), and it immediately works as `./demo dns <action>` — no change to
`./demo` itself. Layout:

```
lab/
  demo              # dispatcher: ./demo <attack> <action>
  lib.sh            # shared helpers (up/down, reset_caches, check, run_poison)
  attacks/arp.sh    # the ARP scenarios
  attack.py         # non-interactive driver for the tool (see below)
```

Each run flushes every host's ARP cache first, so `single` and `many` are
independent — a poison left by one does not bleed into the other.

### single — one target

Target = the **server** (172.30.0.10). Forged identity = a **user** (the
victim). The server's cache entry for the victim flips to the attacker's MAC.
This is the one-victim case.

### many — multiple targets

Targets = **all the users** (victim, host-a, host-b). Forged identity = the
**server**. Every user's cache entry for the server flips to the attacker's
MAC in one run — the tool loops its single `who_i_pretend_to_be_IP` over the
whole target list (`arp_poisoning.poison_arp`).

> Note: "many targets" means one forged identity sent to many victims. The tool
> cannot yet forge a *different* identity per target (what full bidirectional
> MITM needs) — see the limitations below.

Both scenarios are driven non-interactively by `attack.py`, which resolves
targets by IP (via `discover.discover_devices`) and then calls the real
`arp_poisoning.poison_arp`. The interactive `main.py` still works for a live
demo (see below).

## DNS spoofing — `./demo dns inlan` and `./demo dns outlan`

This is the DNS-spoof counterpart of the ARP demo. It is built the same way: a
scenario file `attacks/dns.sh` and a non-interactive driver `dns_attack.py`
that assembles the exact `dns_conf` dict `utils.get_dns_spoofing_config()` would
build interactively, then calls the **real** `dns_spoofing.dns_spoofing()`.

Pieces, in addition to the ARP lab:

```
lab/
  dns_attack.py       # non-interactive driver (in-LAN and out-of-LAN modes)
  attacks/dns.sh      # the DNS scenarios + the forwarding proof
  dnsd/               # the DNS server image (dnsmasq) + its static records
  router/             # the dual-homed router for the out-of-LAN scenario
```

Both DNS servers run the same tiny `dnsmasq` image serving two static records
(`dnsd/dnsmasq.conf`) — the legitimate answers a victim would normally get:

- `bank.example.com -> 172.30.0.10`  — the domain we **hijack**
- `safe.example.net -> 172.30.0.30`  — a **control** we leave alone

Both scenarios also run a **forwarding proof** (see below) showing that
non-spoofed traffic is relayed by the attacker and still works.

### in-LAN — `./demo dns inlan`

The DNS server (`172.30.0.53`) shares the victim's segment, so the tool
impersonates the **DNS server itself**. `./demo dns inlan`:

1. flushes the victim's cache and shows the **Before** state — the victim's ARP
   entry for the DNS server points at the real MAC, `bank` resolves to
   `172.30.0.10` and `safe` to `172.30.0.30`.
2. launches the attacker, which ARP-poisons the victim so the DNS server's IP
   points at the attacker, then sniffs `udp port 53` from the victim and forges
   an `A` answer for `bank.example.com -> 172.30.0.100`, forwarding everything
   else on to the real DNS server.
3. shows the **During** state — the victim's ARP entry now points at the
   attacker, and `bank` resolves to the attacker's `172.30.0.100` (**spoofed**).

The victim's lookups use `dig @172.30.0.53` directly, so no resolver config on
the victim is needed: the query is aimed at the DNS server's IP, and it is the
ARP entry for *that IP* which the attack poisons.

### out-of-LAN — `./demo dns outlan`

Here the DNS server (`upstream-dns`, `172.31.0.53`) lives on the **second**
internal segment `wan`, reachable only through the `gateway` router. The victim
reaches it via its next hop, so the tool impersonates the **gateway** instead of
the DNS server, and relays the non-spoofed queries on across the router. This is
the `is_DNS_in_LAN = False` path of `utils.get_dns_spoofing_config()`.

`./demo dns outlan` tells the same Before / During story, but the poisoned ARP
entry is the victim's entry for the **gateway** (`172.30.0.254`), and `bank` is
hijacked while the query is in transit to the off-segment resolver. The "Before"
step doubles as a check that the victim really can reach the off-segment DNS
server through the real router before the attack starts.

> This stays fully isolated: `wan` is also `internal: true` and the router does
> no NAT and has no default route, so it only bridges the two internal segments.
> "Out of LAN" is *simulated* with a second segment, not a route to the internet.

### The forwarding proof

`safe.example.net` resolving to its real `172.30.0.30` is not, on its own, proof
that the attacker forwarded anything — the victim's poisoned ARP entry can
*heal* (a genuine reply arrives from the real MAC) and the query could then have
gone straight to the real server. So each scenario captures the victim's actual
query frame with `tcpdump -e` and shows its **destination MAC is the
attacker's**: the frame physically goes to the attacker, yet the lookup still
returns the real answer. With `ip_forward=0` on the attacker (see the notes), the
only thing that can carry that query onward is the tool's own layer-2 forward in
`dns_spoofing.dns_callback()`. That is the forwarding, observed rather than
inferred.

> One real detail worth knowing: forged replies come from the attacker's MAC and
> *reinforce* the poisoned neighbour entry, while the control domain's genuine
> reply comes from the real MAC and can *heal* it. The scenarios therefore query
> the hijacked domain first, keep poisoning throughout, and the proof retries a
> few times to catch a frame while the entry is poisoned.

## Running it by hand (for a live presentation)

```bash
# 1. bring up the dummy hosts
docker compose up -d --build server victim host-a host-b

# 2. baseline the victim's view of the server
docker exec lab-victim ping -c1 172.30.0.10
docker exec lab-victim ip neigh                 # 172.30.0.10 -> server's real mac

# 3. launch the attacker tool interactively
docker compose run --rm attacker
#   discover
#   172.30.0.0/24
# then run it again for the attack:
docker compose run --rm attacker
#   arp_poisoning
#   172.30.0.0/24
#   <index of 172.30.0.20 from the printed list>
#   172.30.0.10        (who to impersonate = the server)
#   1                  (delay between rounds, s)
#   -1                 (rounds; -1 = until you Ctrl-C)

# 4. watch the cache flip, in another terminal
watch -n1 docker exec lab-victim ip neigh
#   172.30.0.10 now maps to the ATTACKER's mac

# 5. show the impact
docker exec lab-victim curl -m3 http://172.30.0.10/   # times out while poisoned
```

> The target index in step 3 depends on the order devices answer the discovery
> scan. Pick the row showing `172.30.0.20` from the list the tool prints; don't
> assume it is always `2`.

## Watching the forged packets (optional)

```bash
docker exec -it lab-victim tcpdump -ni eth0 arp
```

You'll see the unsolicited `arp reply 172.30.0.10 is-at <attacker-mac>` frames.
For the DNS demo, watch the forged answers instead:

```bash
docker exec -it lab-victim tcpdump -eni eth0 udp port 53   # -e shows the MACs the proof relies on
docker logs -f lab-dns-server          # in-LAN:  the real server logs the queries it receives
docker logs -f lab-upstream-dns        # out-LAN: the off-segment server logs the relayed queries
```

## Notes / limitations

- The **ARP** scenarios demonstrate cache poisoning and the resulting denial of
  service (the victim's traffic to the server is black-holed at the attacker):
  they do not relay traffic on. The **DNS** scenarios do relay — but only the
  intercepted DNS, and at layer 2 via scapy (`sendp`), not by turning on kernel
  IP forwarding (see the next note). Full MITM interception of *all* the victim's
  traffic is still out of scope.
- Linux updates an **existing** neighbour entry from an unsolicited reply, which
  is why step 2 (warming the cache) makes the flip crisp.
- The attacker container runs with `net.ipv4.ip_forward=0` (set in
  `docker-compose.yml`). A Docker host has it on and containers inherit it, which
  would silently defeat the DNS spoof: the kernel would transparently relay the
  intercepted queries to the real DNS server, whose genuine answer then beats the
  forged one. With it off, the tool's own selective forwarding (scapy `sendp`, raw
  layer-2) is the only path off the attacker. It is harmless to the ARP scenarios.
