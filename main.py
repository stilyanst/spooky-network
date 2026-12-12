import logging
import arp_poisoning
import discover
from utils import setup_logging

TASKS = {"discover": 0, "arp_poisoning": 1}

if __name__ == "__main__":
    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("Starting tool")
    print("WARNING: The tool does NOT validate every single input for now so please be gentle ;D")
    task = input("What to do (discover, arp_poisoning): ")
    logger.info(f"User choice: {task}")
    task_id = TASKS.get(task, None)

    match task_id:
        case 0:
            devices = discover.discover_devices()

            print("\nDiscovered devices:")
            for i, device in enumerate(devices):
                print(f"Dev {i}:\n\tIP: {device['IP']}\n\tMAC: {device['MAC']}")
        case 1:
            arp_poisoning.arp_attack()
        case _:
            print("Not a valid task :(")
