# TODO: Split this file because it is kind of long
import logging
import dns.resolver
from scapy.all import *
import re
import subprocess
import sys
import time


def setup_logging():
    # The logger uses UTC time exlicitly and intentionaly
    # The log time may differ from your local time
    logging.Formatter.converter = time.gmtime

    logging.basicConfig(
        level=logging.INFO,
        format="[%(levelname)-5s] [%(asctime)s.%(msecs)03d UTC] %(filename)s:%(funcName)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
    )


def is_valid_ip(ip: str) -> bool:
    """
    Assume that ip_mask is stripped.
    """
    pattern_ip = r"(\d+)\.(\d+)\.(\d+)\.(\d+)"
    matched = re.match(pattern_ip, ip)

    if not matched:
        return False

    if len(matched[0]) != len(ip):
        return False

    groups = [int(x) for x in matched.groups()]
    if not (
        0 <= groups[0] <= 255
        and 0 <= groups[1] <= 255
        and 0 <= groups[2] <= 255
        and 0 <= groups[3] <= 255
    ):
        return False
    return True


# Notes to the software optimizers who are so diligent to notice that there is indeed a
# code duplication in is_valid_ip and is_valid_ip_mask. This is intentional because
# I like having two different functions. It is nicer.
def is_valid_ip_mask(ip_mask: str) -> bool:
    """
    Assume that ip_mask is stripped.
    We ignore the host part of the IP.
    """
    pattern_ip_mask = r"(\d+)\.(\d+)\.(\d+)\.(\d+)/(\d+)"
    matched = re.match(pattern_ip_mask, ip_mask)

    if not matched:
        return False

    if len(matched[0]) != len(ip_mask):
        return False

    groups = [int(x) for x in matched.groups()]
    if not (
        0 <= groups[0] <= 255
        and 0 <= groups[1] <= 255
        and 0 <= groups[2] <= 255
        and 0 <= groups[3] <= 255
    ):
        return False

    # TODO: Check if this mask check is actully valid
    if not 0 <= groups[4] <= 32:  # noqa: SIM103
        return False

    return True


def print_discovered_devices(devices: list[dict[str, str]]) -> None:
    for i, device in enumerate(devices):
        print(f"Dev {i}:\n\tIP: {device['IP']}\n\tMAC: {device['MAC']}")


def get_apr_poisoning_config(devices):
    logger = logging.getLogger(__name__)

    while True:
        target_nums_input: str = input(
            "Which devices to target?\n\tcomma separated; no spaces; e.g. 0,3,4\n> "
        )
        try:
            target_nums: list[int] = list(map(int, target_nums_input.split(",")))
        # TODO: Use the actual Exception that int would throw
        except Exception:
            print("Invalid targets.")
            logger.exception(f"User provided invalid targets: {target_nums_input}")
            continue
        if len(target_nums) == 0:
            print("No target selected.")
            logger.warning(f"User provided invalid targets: {target_nums_input}")
            continue

        flag = True
        for target_num in target_nums:
            if not 0 <= target_num <= (len(devices) - 1):
                flag = False
                break
        if not flag:
            print("One or more of the specified devices does not exist")
            logger.warning("User specified one or more devices that do not exist")
            continue

        logger.info(f"User chose targets: {target_nums}.")
        break

    # Get the MACs of the targets
    victim_MAC: list[str] = []
    for target_num in target_nums:
        if 0 <= target_num <= len(devices) - 1:
            victim_MAC.append(devices[target_num]["MAC"])

    # Get the IP address that the user wants to impersonate
    while True:
        who_i_pretend_to_be_IP = input("Who do you pretend to be (IP)?\n> ")
        if not is_valid_ip(who_i_pretend_to_be_IP):
            print("Invalid IP.")
            logger.warning(
                f"User provided invalid IP for who_i_pretend_to_be_IP: {who_i_pretend_to_be_IP}"
            )
            continue
        break

    # Get the delay between rounds
    while True:
        try:
            transmission_delay = int(
                input("Transmission delay between rounds\n\tseconds; int value\n> ")
            )
        except Exception as e:
            print("Invalid delay.")
            logger.exception(f"User provided invalid transmission delay")
            continue
        if transmission_delay <= 0:
            print("Invalid delay.")
            logger.warning(
                f"User provided invalid transmission delay: {transmission_delay}"
            )
            continue
        break

    # Get the number of transmission rounds
    while True:
        try:
            num_rounds = int(
                input("How many rounds?\n\t-1 if you want to poison indefinitely.\n> ")
            )
        except Exception as e:
            print("Invalid number of rounds.")
            logger.exception("User provided invalid number of rounds")
            continue
        if num_rounds < 0 and num_rounds != -1:
            print("Invalid number of rounds. Must be int >= 0")
            logger.warning("User provided invalid number of rounds")
            continue
        break

    # Use the MAC of the interface scapy will actually transmit on not the
    # host's hardware MAC (getnode() from sockets returns an int for the wrong interface)
    my_MAC = get_if_hwaddr(conf.iface)

    return {
        "victim_MAC": victim_MAC,
        "who_i_pretend_to_be_IP": who_i_pretend_to_be_IP,
        "my_MAC": my_MAC,
        "num_rounds": num_rounds,
        "transmission_delay": transmission_delay,
    }


def is_valid_domain(domain: str) -> bool:
    pattern = r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$"
    return bool(re.fullmatch(pattern, domain))


# Note, for now it supports only single target DNS spoofing
def get_dns_spoofing_config(devices) -> dict:
    logger = logging.getLogger(__name__)

    while True:
        target_num_input: str = input("Which device to target?\n> ")
        try:
            target_num: int = int(target_num_input)
        # TODO: Use the actual Exception that int would throw
        except Exception:
            print("Invalid targets.")
            logger.exception(f"User provided invalid target: {target_num_input}")
            continue

        if not 0 <= target_num <= (len(devices) - 1):
            print("Device does not exist")
            logger.warning("User specified a device that does not exist")
            continue

        logger.info(f"User chose target: {target_num}.")
        break

    # Get the MAC of the target
    victim_MAC: str = ""
    if 0 <= target_num <= len(devices) - 1:
        victim_MAC = devices[target_num]["MAC"]

    # Get the victim's DNS server IP (the IP address that the user wants to impersonate).
    # Leave it blank to auto detect under the assumption that the DHCP gave the victim the
    # same DNS server as me (same LAN so same DHCP scope). It is important to determine
    # if DNS server is in LAN.

    # If it isnt then i need to impersonate the gateway and forward trafic to it (become a proxy).
    while True:
        who_i_pretend_to_be_IP = input(
            "What is the victim's DNS server IP?\n\tblank to auto-detect (assume shared via DHCP).\n> "
        ).strip()
        if who_i_pretend_to_be_IP == "":
            # Use subprocess to use a linux command to get the actual ip when possible
            # that was assigned by the DHCP
            who_i_pretend_to_be_IP = get_upstream_dns_server()
            if who_i_pretend_to_be_IP is None:
                print("Could not auto detect the DNS server. Please enter it manually.")
                logger.warning("Could not auto-detect the DNS server")
                continue
            logger.info(
                f"Auto-detected DNS server (assumed shared via DHCP): {who_i_pretend_to_be_IP}"
            )
        if not is_valid_ip(who_i_pretend_to_be_IP):
            print("Invalid IP.")
            logger.warning(
                f"User provided invalid IP for who_i_pretend_to_be_IP: {who_i_pretend_to_be_IP}"
            )
            continue
        break
    # TODO: support DNS server out of LAN

    # If the DNS server is in LAN we impersonate it directly and need its MAC. If it is
    # out of LAN the victim reaches it through the gateway so we impersonate the gateway
    # and need the gateway's MAC instead.
    who_i_pretend_to_be_MAC = ""
    if is_IP_in_LAN(who_i_pretend_to_be_IP):
        mac_target_IP = who_i_pretend_to_be_IP
    else:
        # The gateway used to reach the out-of-LAN DNS server.
        _, _, mac_target_IP = conf.route.route(who_i_pretend_to_be_IP)
    for device in devices:
        if device["IP"] == mac_target_IP:
            who_i_pretend_to_be_MAC = device["MAC"]
            break
    if who_i_pretend_to_be_MAC == "":
        raise RuntimeError("who_i_pretend_to_be_MAC cannot be resolved")

        # print("DNS server out of LAN")
        # logger.warning("DNS server out of LAN: NOT YET SUPPORTED")
        # raise UnsupportedOperation("DNS Server out of LAN not supported")

    # Get the delay between rounds
    while True:
        try:
            transmission_delay = int(
                input("""
                    Transmission delay between rounds for the ARP poisoning part of the attack
                    \tseconds; int value
                    > 
                    """)
            )
        except Exception as e:
            print("Invalid delay.")
            logger.exception("User provided invalid transmission delay")
            continue
        if transmission_delay <= 0:
            print("Invalid delay.")
            logger.warning(
                f"User provided invalid transmission delay: {transmission_delay}"
            )
            continue
        break

    # Get the number of transmission rounds
    # Here it must be -1 because it needs to poison as long as the spoofing goes
    num_rounds = -1

    # Use the MAC of the interface scapy will actually transmit on not the
    # host's hardware MAC (getnode() from sockets returns an int for the wrong interface)
    my_MAC = get_if_hwaddr(conf.iface)

    victim_IP: str = devices[target_num]["IP"]

    while True:
        ip_to_redirect_to: str = input(
            "To which IP to redirect the victim?\n\tno mask.\n> "
        )
        if not is_valid_ip(ip_to_redirect_to):
            print("Invalid IP.")
            logger.warning(
                f"User provided invalid IP for ip_to_redirect_to: {ip_to_redirect_to}"
            )
            continue
        break

    while True:
        spoof_list_input: str = input(
            f"Which domains to redirect to target IP ({ip_to_redirect_to})?"
            "\n\tcomma-separated; no spaces"
            "\n> "
        )
        spoof_list: list[str] = spoof_list_input.split(",")
        if len(spoof_list) == 0:
            print("Invalid spoof list")
            logger.warning(f"User provided invalid spoof list: {spoof_list_input}")
            continue
        all_valid_domains = True
        for domain in spoof_list:
            if not is_valid_domain(domain):
                all_valid_domains = False
                print(f"{domain} is not a valid domain")
                break
        if not all_valid_domains:
            continue
        break

    is_in_LAN = is_IP_in_LAN(who_i_pretend_to_be_IP)

    # Need to pretend to be the gateway
    if not is_in_LAN:
        who_i_pretend_to_be_IP = next_hop_ip(who_i_pretend_to_be_IP)

    return {
        "arp_conf": {
            "victim_MAC": [victim_MAC],
            "who_i_pretend_to_be_IP": who_i_pretend_to_be_IP,
            "my_MAC": my_MAC,
            "num_rounds": num_rounds,
            "transmission_delay": transmission_delay,
        },
        "victim_IP": victim_IP,
        "is_DNS_in_LAN": is_in_LAN,
        "ip_to_redirect_to": ip_to_redirect_to,
        "spoof_list": spoof_list,
        "who_i_pretend_to_be_IP": who_i_pretend_to_be_IP,
        "victim_MAC": victim_MAC,
        "who_i_pretend_to_be_MAC": who_i_pretend_to_be_MAC,
        "my_MAC": my_MAC,
    }


def is_private_IP(ip: str) -> bool:
    a, b, _, _ = map(int, ip.split("."))

    return a == 10 or (a == 172 and 16 <= b <= 31) or (a == 192 and b == 168)


def get_upstream_dns_server() -> str | None:
    """
    Try to discovery of the real upstream DNS server (the one DHCP most likely gave
    us too), skipping the local stub resolver such as systemd-resolved's 127.0.0.53.
    Returns None if nothing usable is found.
    """
    logger = logging.getLogger(__name__)

    # systemd-resolved hides the real upstream behind the 127.0.0.53 stub, so ask it
    # directly instead of trusting /etc/resolv.conf.
    try:
        output = subprocess.run(
            ["resolvectl", "dns"], capture_output=True, text=True, check=True
        ).stdout
        for token in output.split():
            if is_valid_ip(token) and not token.startswith("127."):
                return token
    except Exception:
        logger.exception("Could not query resolvectl for the upstream DNS server")

    # Fall back to /etc/resolv.conf but drop loopback stubs.
    for nameserver in dns.resolver.get_default_resolver().nameservers:
        nameserver = str(nameserver)
        if is_valid_ip(nameserver) and not nameserver.startswith("127."):
            return nameserver

    return None


def is_IP_in_LAN(ip: str) -> bool:
    """
    True if the IP is directly reachable on the local network, False if it is reached
    through a gateway (i.e. out of LAN). Uses scapy's view of the routing table: an
    on-link destination has no gateway ("0.0.0.0").
    """
    _, _, gateway = conf.route.route(ip)
    return gateway == "0.0.0.0"


def next_hop_ip(ip: str) -> str:
    """The IP the host ARPs for to reach `ip`: `ip` itself if on-link,
    otherwise the gateway."""
    _, _, gateway = conf.route.route(ip)
    return ip if gateway == "0.0.0.0" else gateway
