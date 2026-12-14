import logging
from utils import is_valid_ip_mask
from scapy.all import *


def discover_devices(network: str | None = None) -> list[dict[str, str]]:
    logger = logging.getLogger(__name__)

    while not network:
        network = input(
            "Which network to scan?\n"
            "\tProvide an IP address with its subnet mask.\n"
            "\tThe host portion of the IP address will be ignored.\n"
            "\tExample: 192.168.178.115/24\n"
            "> "
        )

        network = network.strip()
        if is_valid_ip_mask(network):
            break
        logger.debug(f"User provided invalid <ip>/<mask> {network}")

    logger.info(f"Starting discovery on {network}")
    arp = ARP(pdst=network)
    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = broadcast / arp

    answered, unanswered = srp(packet, timeout=3, verbose=False)

    logger.info(f"Finished discovery on {network}")

    devices = []
    for sent, received in answered:
        devices.append({"IP": received.psrc, "MAC": received.hwsrc})

    logger.debug(f"Discovered devices: {devices}")
    return devices
