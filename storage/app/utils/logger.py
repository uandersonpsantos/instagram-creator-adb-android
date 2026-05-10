import logging
import os
from datetime import datetime

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[32m"
CYAN = "\033[36m"
YELLOW = "\033[33m"
RED = "\033[31m"
WHITE = "\033[37m"


class ColorFormatter(logging.Formatter):
    FORMAT = "%(asctime)s - %(message)s"
    DATE_FORMAT = "%H:%M:%S"

    def format(self, record):
        log_fmt = self.FORMAT

        if record.levelno == logging.INFO:
            if "[OK]" in record.msg:
                log_fmt = f"{GREEN}{BOLD}{log_fmt}{RESET}"
            else:
                log_fmt = f"{CYAN}{log_fmt}{RESET}"
        elif record.levelno == logging.ERROR:
            log_fmt = f"{RED}{BOLD}{log_fmt}{RESET}"
        elif record.levelno == logging.WARNING:
            log_fmt = f"{YELLOW}{log_fmt}{RESET}"

        formatter = logging.Formatter(log_fmt, datefmt=self.DATE_FORMAT)
        return formatter.format(record)


def configure_logger(name, file_path=None, level="INFO"):
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level))
    logger.handlers.clear()

    console = logging.StreamHandler()
    console.setFormatter(ColorFormatter())
    logger.addHandler(console)

    if file_path:
        folder = os.path.dirname(file_path)
        if folder and not os.path.exists(folder):
            os.makedirs(folder)

        file_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        fh = logging.FileHandler(file_path, encoding="utf-8")
        fh.setFormatter(file_formatter)
        logger.addHandler(fh)

    return logger


def log_info(msg):
    logging.getLogger("main").info(msg)


def log_error(msg):
    logging.getLogger("main").error(msg)


def log_success(msg):
    logging.getLogger("main").info(f"[OK] {msg}")


def log_warning(msg):
    logging.getLogger("main").warning(msg)
