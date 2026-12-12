import logging
import time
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
