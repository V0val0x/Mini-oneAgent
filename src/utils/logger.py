"""
Logging module for whole project.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from colorama import Fore, Style, init

# colorama initialisation to support colors in terminal
init(autoreset=True)


class ColoredFormatter(logging.Formatter):
    """Formats logs with color support."""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT,
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Formats log record adding color."""
        log_color = self.COLORS.get(record.levelname, '')
        record.levelname = f"{log_color}{record.levelname}{Style.RESET_ALL}"
        return super().format(record)


def setup_logger(
    name: str,
    level: str = "INFO",
    log_file: Optional[Path] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Sets up the logger and returns it with beautiful logs.
    
    Args:
        name: logger name (default __name__)
        level: logger level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: path to file for saving logs (optional)
        format_string: custom string format (optional)
    
    Returns:
        configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # delete existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # default format
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # handler for console with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    console_formatter = ColoredFormatter(format_string)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # handler for file (if exist)
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(getattr(logging, level.upper()))
        file_formatter = logging.Formatter(format_string)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Gets or crates logger with default settings.
    
    Args:
        name: logger name (default __name__)
        level: logger level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        logger
    """
    return setup_logger(name, level)

