# Publisher: ToshiroSky
# All rights reserved.

"""
logging_setup.py

File-based logging for the Auto Clicker app.

Log location:
    %APPDATA%\\Auto Clicker\\Logs\\auto_clicker.log

The base directory (%APPDATA%\\Auto Clicker) comes from
app_paths.get_app_dir(), the same helper config.py uses for
config.json - so on a normal Windows install you'll end up with:

    %APPDATA%\\Auto Clicker\\
        config.json
        Logs\\
            auto_clicker.log
            auto_clicker.log.1   (rotated backup)
            auto_clicker.log.2
            ...

Behavior:
- Rotates automatically (2 MB per file, keeps 5 backups) so logs never grow
  unbounded on a machine that's left running for a long time.
- Captures uncaught exceptions (crashes) via sys.excepthook and logs the
  full traceback before the app exits.
- Exposes get_logger(name) for per-module loggers, all writing to the same
  file under the "auto_clicker" namespace.
"""

import sys
import os
import logging
import traceback
from logging.handlers import RotatingFileHandler

from config.app_paths import get_app_dir

LOGS_FOLDER_NAME = "Logs"
LOG_FILE_NAME = "auto_clicker.log"

MAX_LOG_BYTES = 2 * 1024 * 1024  # 2 MB per file
BACKUP_COUNT = 5                 # keep auto_clicker.log.1 .. .5

_configured = False
_log_path = None


# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------
def get_logs_dir():
    """Return (and create) the Logs subfolder, e.g.
    %APPDATA%\\Auto Clicker\\Logs - the same base directory config.json
    lives in (see app_paths.get_app_dir)."""
    logs_dir = os.path.join(get_app_dir(), LOGS_FOLDER_NAME)
    try:
        os.makedirs(logs_dir, exist_ok=True)
    except OSError:
        pass
    return logs_dir


def get_log_file_path():
    """Full path to the active log file (mainly useful for an
    'Open log folder' menu action)."""
    return _log_path or os.path.join(get_logs_dir(), LOG_FILE_NAME)


# ----------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------
def setup_logging(level=logging.INFO):
    """Configure the root 'auto_clicker' logger with a rotating file
    handler under Logs/, and hook sys.excepthook so uncaught exceptions
    (crashes) get written there too.

    Safe to call more than once; only configures handlers on the first
    call. Call this once, early, before creating QApplication.
    """
    global _configured, _log_path
    logger = logging.getLogger("auto_clicker")
    if _configured:
        return logger

    logger.setLevel(level)

    logs_dir = get_logs_dir()
    _log_path = os.path.join(logs_dir, LOG_FILE_NAME)

    try:
        handler = RotatingFileHandler(
            _log_path,
            maxBytes=MAX_LOG_BYTES,
            backupCount=BACKUP_COUNT,
            encoding="utf-8",
        )
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    except OSError:
        # If the Logs folder can't be written to for some reason, fall back
        # to a null handler so logging calls elsewhere in the app don't
        # raise and take the whole thing down.
        logger.addHandler(logging.NullHandler())

    # Console output, but only when a real console is attached.
    # A windowed (non-console) PyInstaller/Nuitka build has sys.stdout /
    # sys.stderr set to None, so this stays silent there and only shows
    # up when running from source in a terminal - handy during dev
    # without touching the file handler's plain-text format above.
    if sys.stderr is not None:
        try:
            console_handler = logging.StreamHandler(sys.stderr)
            console_handler.setFormatter(formatter)
            console_handler.setLevel(level)
            logger.addHandler(console_handler)
        except Exception:
            # Console logging is a nice-to-have; never let it stop the
            # rest of setup_logging() from completing.
            pass

    logger.propagate = False

    _install_excepthook(logger)
    _configured = True

    logger.info("=" * 60)
    logger.info("Auto Clicker starting up. Log file: %s", _log_path)
    return logger


def _install_excepthook(logger):
    """Log any uncaught exception (i.e. a crash) with a full traceback
    before handing off to whatever the previous excepthook was (which by
    default prints to stderr and lets the process die)."""
    previous_hook = sys.excepthook

    def _handle_exception(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            previous_hook(exc_type, exc_value, exc_tb)
            return

        logger.critical(
            "Unhandled exception (crash):\n%s",
            "".join(traceback.format_exception(exc_type, exc_value, exc_tb)),
        )
        previous_hook(exc_type, exc_value, exc_tb)

    sys.excepthook = _handle_exception


def get_logger(name=None):
    """Get a logger under the 'auto_clicker' namespace. Call
    setup_logging() once at startup before relying on this to have a
    file handler attached."""
    if name:
        return logging.getLogger(f"auto_clicker.{name}")
    return logging.getLogger("auto_clicker")