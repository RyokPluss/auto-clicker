# Publisher: ToshiroSky
# All rights reserved.

"""
settings_controller.py

Bridges the UI (ClickSettingsPanel + whatever else the window wants
persisted - hotkey, minimize preference) with config.py's load/save.
Split out of auto_clicker_app.py.

The window still owns *when* to save (e.g. "not while we're in the
middle of applying loaded settings back into the widgets"), but this
class owns *what* gets gathered/applied and doesn't know about Qt
widgets directly - it only talks to objects that expose
gather_settings()/apply_settings(), so it isn't tied to
ClickSettingsPanel specifically either.
"""

from config.config import load_config, save_config


class SettingsController:
    """
    Usage:
        settings = SettingsController(
            click_panel,
            get_extra=lambda: {
                "hotkey": hotkey_ctrl.hotkey,
                "hotkey_display": hotkey_ctrl.hotkey_display,
                "minimize_to_tray_preference": tray_ctrl.minimize_preference,
            },
        )
        data = settings.load()   # -> apply to click_panel + return extras
        ...
        settings.save(extra={...})
    """

    def __init__(self, click_panel):
        self._click_panel = click_panel
        self.suppressed = False

    def load(self):
        """Loads config.json, applies the click-form fields onto the
        panel, and returns the full loaded dict so the caller can pull
        out the non-panel fields (hotkey, minimize preference) itself."""
        data = load_config()
        self.suppressed = True
        try:
            self._click_panel.apply_settings(data)
        finally:
            self.suppressed = False
        return data

    def save(self, extra=None):
        """Gathers the panel's current fields plus whatever extra
        fields the caller supplies (hotkey, minimize preference, ...)
        and writes them to config.json. No-ops while suppressed (i.e.
        while load() is still applying values back into the panel, to
        avoid a pointless save-what-we-just-loaded round-trip)."""
        if self.suppressed:
            return
        data = self._click_panel.gather_settings()
        data.update(extra or {})
        save_config(data)
