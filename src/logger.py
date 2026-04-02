import logging
import os
from datetime import datetime

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # Log en consola
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)

        # Log en archivo
        os.makedirs("logs", exist_ok=True)
        filename = f"logs/etl_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(filename, encoding="utf-8")
        file_handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        logger.addHandler(console)
        logger.addHandler(file_handler)

    return logger