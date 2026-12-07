# Shared helpers for the lab demos.
# Sourced by ./demo and by the per-attack scripts in attacks/.
# Not meant to be executed on its own.

NET=172.30.0.0/24
SERVER=172.30.0.10
VICTIM=172.30.0.20
HOSTA=172.30.0.30
HOSTB=172.30.0.40

GREEN=$'\e[32m'; BOLD=$'\e[1m'; RST=$'\e[0m'
say()  { echo; echo "${BOLD}== $* ==${RST}"; }
pass() { echo "   ${GREEN}$*${RST}"; }

real_mac() { docker exec "lab-$1" cat /sys/class/net/eth0/address; }

# Build images and start the dummy hosts (attacker is started on demand).
up() {
  docker compose up -d --build server victim host-a host-b >/dev/null
  docker compose build attacker >/dev/null
  sleep 1
}

lab_down() { docker compose --profile manual down -v; }

# Flush every host's neighbour cache so each scenario starts clean and
# independent of any poisoning left behind by a previous run.
reset_caches() {
  for c in server victim host-a host-b; do
    docker exec "lab-$c" ip neigh flush dev eth0 || {
      echo "WARN: could not flush cache on lab-$c (needs NET_ADMIN)"; }
  done
}

# run_poison <impersonate-ip> <comma-separated-target-ips>
# Drives the real tool code non-interactively via lab/attack.py.
run_poison() {
  docker compose run --rm -T attacker \
    python lab/attack.py --network "$NET" --impersonate "$1" \
    --targets "$2" --rounds 5 --delay 1 2>/dev/null | grep '^\[attack\]'
}

# check <container-short> <looked-up-ip> <expected-real-mac> <label>
check() {
  local neigh; neigh=$(docker exec "lab-$1" ip neigh show "$2" || true)
  echo "   $4: ${neigh:-<no entry>}"
  if [[ -n "$neigh" ]] && echo "$neigh" | grep -qi lladdr \
       && ! echo "$neigh" | grep -qi "$3"; then
    pass "POISONED  ($2 no longer points at the real mac $3)"
  else
    echo "   (points at real mac $3 — not poisoned)"
  fi
}
