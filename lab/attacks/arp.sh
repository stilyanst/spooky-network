# ARP cache-poisoning scenarios.
# Sourced by ./demo; relies on the helpers in lib.sh.
#
# Every attack script must define a `run <action>` function. ./demo discovers
# this file automatically, so adding a new attack = dropping a new file here.

arp_single() {
  up; reset_caches
  local vmac; vmac=$(real_mac victim)
  say "SINGLE TARGET — poison the SERVER, pretending to be the victim ($VICTIM)"
  echo "   victim's real mac = $vmac"
  docker exec lab-server ping -c1 -W1 "$VICTIM" >/dev/null 2>&1 || true   # warm cache
  say "Before"; check server "$VICTIM" "$vmac" "server's cache for the victim"
  say "Attack";  run_poison "$VICTIM" "$SERVER"
  say "After";   check server "$VICTIM" "$vmac" "server's cache for the victim"
}

arp_many() {
  up; reset_caches
  local smac; smac=$(real_mac server)
  say "MANY TARGETS — poison all USERS, pretending to be the server ($SERVER)"
  echo "   server's real mac = $smac"
  for u in victim host-a host-b; do
    docker exec "lab-$u" ping -c1 -W1 "$SERVER" >/dev/null 2>&1 || true   # warm caches
  done
  say "Before"
  check victim "$SERVER" "$smac" "victim's cache for the server"
  check host-a "$SERVER" "$smac" "host-a's cache for the server"
  check host-b "$SERVER" "$smac" "host-b's cache for the server"
  say "Attack"; run_poison "$SERVER" "$VICTIM,$HOSTA,$HOSTB"
  say "After"
  check victim "$SERVER" "$smac" "victim's cache for the server"
  check host-a "$SERVER" "$smac" "host-a's cache for the server"
  check host-b "$SERVER" "$smac" "host-b's cache for the server"
}

# Entry point ./demo calls: ./demo arp <action>
run() {
  case "${1:-}" in
    single) arp_single ;;
    many)   arp_many ;;
    up)     up; docker compose ps ;;
    down)   lab_down ;;
    *) echo "arp: action must be one of: single | many | up | down"; exit 2 ;;
  esac
}
