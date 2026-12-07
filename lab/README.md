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
  ├─ server    172.30.0.10   python http.server   (impersonated host)
  ├─ victim    172.30.0.20   (ARP cache we poison)
  ├─ host-a    172.30.0.30   filler for discovery
  ├─ host-b    172.30.0.40   filler for discovery
  └─ attacker  172.30.0.100  the tool (NET_RAW/NET_ADMIN, started on demand)
```

## Quick start

The runner is `./demo <attack> <action>`. The only attack today is `arp`:

```bash
cd lab
./demo arp single   # SINGLE target: poison the server, impersonating a user
./demo arp many     # MANY targets:  poison all users, impersonating the server
./demo arp up       # just build + start the dummy hosts
./demo arp down     # tear it all down (removes the network too)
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

## Notes / limitations

- This demonstrates **ARP cache poisoning** and the resulting denial of service
  (victim's traffic to the server is black-holed at the attacker). Full MITM
  *interception* would additionally require the attacker to enable IP forwarding
  and relay the traffic — the tool doesn't do that yet (`NET_ADMIN` is already
  granted so it can, if you extend it).
- Linux updates an **existing** neighbour entry from an unsolicited reply, which
  is why step 2 (warming the cache) makes the flip crisp.
