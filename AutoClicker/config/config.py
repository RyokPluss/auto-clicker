# Publisher: ToshiroSky
# All rights reserved.

"""
config.py

Loads/saves the app's persisted settings (window state, last-used click
params, hotkey, tray preference, etc.) as JSON in the Windows config
directory, resolved via Qt's QStandardPaths so it lands in the right
place (%APPDATA%) without any platform-specific code here.

Split out of auto_clicker_app.py so config logic and its tests don't
have to drag in the whole PyQt window/dialog stack.
"""

import os
import json
import tempfile
from typing import Literal, Optional

from pydantic import BaseModel, ValidationError, field_validator

from config.app_paths import get_app_dir
from utils.logging_setup import get_logger

log = get_logger("config")


def _get_config_path():
    # Shared with logging_setup.py (see app_paths.py) so config.json
    # and Logs\ are guaranteed to land under the same base directory.
    return os.path.join(get_app_dir(), "config.json")


CONFIG_PATH = _get_config_path()

# ---------------------------------------------------------------------
# Schema + validation
#
# load_config() previously only checked that keys existed against a
# plain DEFAULT_CONFIG dict, so a hand-edited or corrupted config.json
# with e.g. "ms": "not-a-number" would pass straight through and only
# blow up later, deep inside the UI, when something finally tried
# int() on it.
#
# AppConfig (a pydantic model) now owns both the schema and the
# validation rules in one place. Fields are still kept as *strings*
# for the numeric ones (hours/mins/secs/ms/repeat_count/x/y) since
# that's the shape the Qt line-edit widgets in click_settings_panel.py
# read/write directly - only the *values* are validated.
# ---------------------------------------------------------------------
MouseButton = Literal["Left", "Right", "Middle"]
ClickType = Literal["Single", "Double"]
RepeatMode = Literal["until_stopped", "repeat_count"]
PositionMode = Literal["current", "fixed"]
TrayPreference = Optional[Literal["tray", "taskbar"]]

_NON_NEGATIVE_INT_FIELDS = {"hours", "mins", "secs", "ms", "repeat_count"}
_INT_FIELDS = {"x", "y"}


class AppConfig(BaseModel):
    hours: str = "0"
    mins: str = "0"
    secs: str = "0"
    ms: str = "100"
    mouse_button: MouseButton = "Left"
    click_type: ClickType = "Single"
    repeat_mode: RepeatMode = "repeat_count"
    repeat_count: str = "1"
    position_mode: PositionMode = "current"
    x: str = "0"
    y: str = "0"
    hotkey: str = "<f6>"
    hotkey_display: str = "F6"
    minimize_to_tray_preference: TrayPreference = None

    @field_validator(*_NON_NEGATIVE_INT_FIELDS)
    @classmethod
    def _check_non_negative_int_str(cls, v):
        if not isinstance(v, str) or int(v) < 0:
            raise ValueError("must be a non-negative integer string")
        return v

    @field_validator(*_INT_FIELDS)
    @classmethod
    def _check_int_str(cls, v):
        if not isinstance(v, str):
            raise ValueError("must be an integer string")
        int(v)  # raises ValueError for pydantic to catch if not numeric
        return v

    @field_validator("hotkey", "hotkey_display")
    @classmethod
    def _check_non_empty(cls, v):
        if not isinstance(v, str) or len(v) == 0:
            raise ValueError("must be a non-empty string")
        return v


# Plain dict form, kept for backwards compatibility with modules that
# import DEFAULT_CONFIG directly (e.g. hotkey_controller.py) and for
# callers of load_config()/save_config(), which still speak plain
# dicts rather than AppConfig instances.
DEFAULT_CONFIG = AppConfig().model_dump()


def get_macros_dir():
    """Return the user-writable directory used by Save/Load macro."""
    macros_dir = os.path.join(os.path.dirname(CONFIG_PATH), "Macros")
    try:
        os.makedirs(macros_dir, exist_ok=True)
    except OSError:
        log.exception("Could not create the macro directory: %s", macros_dir)
    return macros_dir


def _validate(merged):
    """Validates `merged` (a dict already seeded with DEFAULT_CONFIG
    and overlaid with whatever known keys came from config.json)
    against AppConfig. Any field that fails validation is reset to its
    default and logged, then validation is retried - repeating until
    everything passes. This mirrors the old per-field-fallback
    behavior but gets the actual rules (types/ranges/choices) from the
    pydantic model instead of a hand-rolled predicate table."""
    data = dict(merged)
    while True:
        try:
            return AppConfig.model_validate(data).model_dump()
        except ValidationError as exc:
            changed = False
            for err in exc.errors():
                key = err["loc"][0]
                if data.get(key) != DEFAULT_CONFIG.get(key):
                    log.warning(
                        "config.json field %r had an invalid value (%r); "
                        "resetting it to the default.", key, data.get(key),
                    )
                    data[key] = DEFAULT_CONFIG[key]
                    changed = True
            if not changed:
                # Nothing left we can fix by falling back to defaults
                # (shouldn't happen since DEFAULT_CONFIG is always
                # valid) - bail out to all-defaults rather than loop
                # forever.
                log.error("Could not fully validate config; using defaults.")
                return dict(DEFAULT_CONFIG)


def load_config():
    if not os.path.exists(CONFIG_PATH):
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("config.json root is not an object")
        merged = dict(DEFAULT_CONFIG)
        merged.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
        return _validate(merged)
    except (json.JSONDecodeError, OSError, ValueError):
        log.exception("Failed to load config.json; using defaults.")
        return dict(DEFAULT_CONFIG)


def save_config(data):
    """
    Writes config.json atomically: serialize to a temp file in the same
    directory, flush + fsync it to disk, then os.replace() it over the
    real path. os.replace() is atomic on Windows, so a reader (or a
    crash/power loss/forced-quit mid-write) only ever sees the old
    complete file or the new complete file - never a truncated/partial
    one that would otherwise silently fall back to DEFAULT_CONFIG and
    lose the user's settings.
    """
    config_dir = os.path.dirname(CONFIG_PATH)
    try:
        os.makedirs(config_dir, exist_ok=True)

        fd, tmp_path = tempfile.mkstemp(
            prefix=".config.", suffix=".tmp", dir=config_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_path, CONFIG_PATH)
        except OSError:
            try:
                os.remove(tmp_path)
            except OSError:
                pass
            raise
    except OSError:
        log.exception("Failed to save config.json.")