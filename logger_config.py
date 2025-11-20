import logging

def setup_logger():
    """Sets up and configures the main logger for the application, outputting to console and 'bot.log'."""
    # Use a specific name for the logger
    logger = logging.getLogger("TelegramAI")
    logger.setLevel(logging.INFO)

    # Avoid adding duplicate handlers if file is reloaded or function is called multiple times
    if not logger.handlers:
        # Handler to write logs to a file
        file_handler = logging.FileHandler("bot.log")
        # Handler to print logs to the console
        stream_handler = logging.StreamHandler()

        formatter = logging.Formatter(
            "%(asctime)s — %(levelname)s — %(message)s"
        )

        file_handler.setFormatter(formatter)
        stream_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)

    return logger