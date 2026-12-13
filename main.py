import logging
import arp_poisoning
import discover
from utils import print_discovered_devices, setup_logging

TASKS = {"discover": 0, "arp_poisoning": 1}


def user_agreement() -> bool:
    print(
        "\n!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"
        "YOU HAVE SELECTED A MALICIOUS OPERATION.\n"
        "PLEASE CONFIRM THAT YOU UNDERSTAND THE CONSEQUENCES FOR DOING SO.\n"
        "YOU CONFIRM THAT YOU TAKE FULL RESPONSIBILITY FOR YOUR ACTIONS.\n"
        "THE AUTHOR OF THE TOOL CANNOT BE HELD LIABLE FOR ITS USE."
        "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n"
    )
    print("To confirm your choice type: YES")
    confirmation = input("> ")
    return confirmation == "YES"


if __name__ == "__main__":
    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("Starting tool")
    print(
        "WARNING: The tool does NOT validate every single input for now so please be gentle ;D"
    )
    task = input("What to do (discover, arp_poisoning): ")
    logger.info(f"User choice: {task}")
    task_id = TASKS.get(task, None)

    match task_id:
        case 0:
            devices = discover.discover_devices()

            print("\nDiscovered devices:")
            print_discovered_devices(devices)
        case 1:
            if user_agreement():
                arp_poisoning.arp_attack()
            else:
                print("Unsuccessful confirmation. Exiting...")
        case _:
            print("Not a valid task :(")
