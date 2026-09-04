# Publisher: ToshiroSky
# All rights reserved.

"""
app_paths.py

Single source of truth for "where does Auto Clicker keep its
writable, user-specific files on disk" - config.json, Logs\\, and
Macros\\ all live directly under this one directory.

Why this exists: config.py and logging_setup.py used to each compute
this base directory independently - config.py via
QStandardPaths.GenericConfigLocation, logging_setup.py via
QStandardPaths.AppConfigLocation. AppConfigLocation folds in
QCoreApplication::applicationName()/organizationName(), neither of
which main() ever set, so depending on the Qt version/platform the
two could resolve to different folders - silently splitting the log
file away from config.json despite logging_setup.py's own docstring
claiming they were "the same folder."

GenericConfigLocation doesn't depend on applicationName/
organizationName being set, so it's stable regardless of whether (or
when, relative to QApplication construction) those get set - which
is what makes it safe to share between the two modules.
"""

import os

from PyQt6.QtCore import QStandardPaths

APP_FOLDER_NAME = "Auto Clicker"


def get_app_dir():
    """Return (and create) the app's single writable base directory,
    e.g. %APPDATA%\\Auto Clicker on Windows. config.json, Logs\\, and
    Macros\\ are all resolved relative to this."""
    base_dir = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.GenericConfigLocation
    )
    if not base_dir:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    app_dir = os.path.join(base_dir, APP_FOLDER_NAME)
    try:
        os.makedirs(app_dir, exist_ok=True)
    except OSError:
        pass
    return app_dir
