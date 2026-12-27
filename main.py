import logging
import sys

import arp_poisoning
import discover
import dns_spoofing
from utils import get_apr_poisoning_config, get_dns_spoofing_config, print_discovered_devices, setup_logging

TASKS = {"discover": 0, "arp_poisoning": 1, "dns_spoofing": 2}


def user_agreement() -> bool:
    print("""



!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

                         SECURITY WARNING

!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

You are about to execute a potentially malicious operation.

Before proceeding, please acknowledge the following:

  [1] You understand the potential consequences of this operation.
  [2] You have explicit authorization to perform this operation.
  [3] You accept full responsibility for your actions.
  [4] You understand that unauthorized use may violate applicable laws.

The author of this tool assumes no responsibility for misuse
or damages resulting from its operation.

!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!



""")

    confirmation = input('Type "I ACCEPT" to proceed: ').strip()
    return confirmation == "I ACCEPT"


if __name__ == "__main__":
    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("Starting tool")
    task = input("What to do?\n\tdiscover, arp_poisoning, dns_spoofing\n> ")
    logger.info(f"User choice: {task}")
    task_id = TASKS.get(task, None)

    match task_id:
        case 0:
            if not user_agreement():
                print("Unsuccessful confirmation. Exiting...")
                sys.exit(0)

            devices = discover.discover_devices()
            print("\nDiscovered devices:")
            print_discovered_devices(devices)
        case 1:
            if not user_agreement():
                print("Unsuccessful confirmation. Exiting...")
                sys.exit(0)

            devices = discover.discover_devices()
            print_discovered_devices(devices)

            arp_conf = get_apr_poisoning_config(devices)
            arp_poisoning.arp_attack(arp_conf)

        case 2:
            if not user_agreement():
                print("Unsuccessful confirmation. Exiting...")
                sys.exit(0)

            devices = discover.discover_devices()
            print_discovered_devices(devices)

            dns_conf = get_dns_spoofing_config(devices)

            dns_spoofing.dns_spoofing(dns_conf)
        case _:
            print("Not a valid task :(")
