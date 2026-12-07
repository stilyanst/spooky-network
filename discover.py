import logging

from scapy.all import *

from utils import setup_logging


def discover_devices(network: str) -> list[dict[str, str]]:
    logger = logging.getLogger(__name__)

    logger.info(f"Starting discovery on {network}")

    arp = ARP(pdst=network)
    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = broadcast / arp

    answered, unanswered = srp(
        packet,
        timeout=3,
        verbose=False
    )
    logger.info(f"Finished discovery on {network}")

    devices = []

    for sent, received in answered:
        devices.append({
            "IP": received.psrc,
            "MAC": received.hwsrc
        })

    return devices

