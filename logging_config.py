import logging

def setup_logger():
    """
    Sets up the root logger configuration using logging.basicConfig.
    Logs are directed to both 'bot.log' file and the console stream.
    Level is set to DEBUG to troubleshoot the Ollama API call.
    """
    logging.basicConfig(
        # --- CHANGED: Set level to DEBUG ---
        level=logging.DEBUG, 
        # --- You also need to change the format to include the logger name, which is helpful ---
        format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
        # Ensures logs go to both a file and the console stream
        handlers=[
            logging.FileHandler("bot.log"),
            logging.StreamHandler()
        ]
    )
    # Return the named logger instance for use in other modules
    return logging.getLogger("TelegramAI")