# Publisher: ToshiroSky
# All rights reserved.

"""
app_icon.py

Single source of truth for "where is the app icon on disk right now".

Icons live under assets/icons/ (icon.png / icon.ico). At runtime
(window icon, tray icon) we always hand Qt the .png - QIcon loads PNG
fine, so there's no need to do anything special just to show an icon
in a window or tray.

The .ico sibling isn't loaded by this module at all; it's consumed
directly by Nuitka's --windows-icon-from-ico flag at build time (see
AutoClicker.windows.build.ps1) to brand the .exe itself, which is a
separate concern from "what QIcon does the running app use".

The one thing this module does have to handle is *where* assets/ is:
  - Running from source: right next to this file.
  - Running as a Nuitka --onefile build: Nuitka unpacks bundled data
    (added via --include-data-files) into a temp dir at run time and,
    unlike PyInstaller, points this module's own __file__ at that same
    temp dir - so a plain os.path.dirname(__file__) already resolves
    correctly with no extra frozen-app special-casing needed.
"""

import os

ICON_RELATIVE_PATH = os.path.join("assets", "icons", "icon.png")
RECORD_ICON_RELATIVE_PATH = os.path.join("assets", "icons", "record.png")
PLAYBACK_ICON_RELATIVE_PATH = os.path.join("assets", "icons", "playback.png")


def _base_dir():
    # This module lives in utils/, one level below the project root
    # that assets/ hangs off of, so go up one extra level to get back
    # to it. Otherwise works unmodified for: running from source, a
    # Nuitka --standalone dist folder, and a Nuitka --onefile build
    # (see module docstring).
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_icon_path():
    """Absolute path to the app icon PNG, or None if it's missing."""
    path = os.path.join(_base_dir(), ICON_RELATIVE_PATH)
    return path if os.path.isfile(path) else None


def _get_asset_path(relative_path):
    path = os.path.join(_base_dir(), relative_path)
    return path if os.path.isfile(path) else None


def get_record_icon_path():
    return _get_asset_path(RECORD_ICON_RELATIVE_PATH)


def get_playback_icon_path():
    return _get_asset_path(PLAYBACK_ICON_RELATIVE_PATH)
