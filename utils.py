import logging
import re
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
