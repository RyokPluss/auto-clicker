# Publisher: ToshiroSky
# All rights reserved.

"""
hotkey_controller.py

Owns the GlobalHotKeys lifecycle: registering the current hotkey,
tearing it down and re-registering after the user picks a new one (or
after a bad/unusable saved hotkey forces a fallback to the default),
and running the capture dialog.

Split out of auto_clicker_app.py. Depends only on pynput, config's
DEFAULT_CONFIG, and dialogs.HotkeyCaptureDialog - not on the click
engine or the rest of the window, since all it produces is "the hotkey
changed, and here's what it should say on the buttons."
"""

from pynput.keyboard import GlobalHotKeys

from config.config import DEFAULT_CONFIG
from ui.dialogs import HotkeyCaptureDialog
from utils.logging_setup import get_logger

log = get_logger("hotkey_controller")


class HotkeyController:
    """
    Usage:
        controller = HotkeyController(on_toggle=self._toggle_clicking)
        controller.set_hotkey(saved_hotkey, saved_display)
        controller.start()
        ...
        if controller.capture_new_hotkey(parent_widget):
            # controller.hotkey / controller.hotkey_display now updated,
            # and the listener has already been re-registered
            save_settings()
    """

    def __init__(self, on_toggle):
        self._on_toggle = on_toggle
        self.hotkey = DEFAULT_CONFIG["hotkey"]
        self.hotkey_display = DEFAULT_CONFIG["hotkey_display"]
        self._listener = None

    def set_hotkey(self, hotkey, display):
        """Call before start(), e.g. right after loading saved settings."""
        self.hotkey = hotkey or DEFAULT_CONFIG["hotkey"]
        self.hotkey_display = display or DEFAULT_CONFIG["hotkey_display"]

    def start(self):
        """(Re)registers the global hotkey listener for self.hotkey,
        falling back to the default hotkey if registration fails (e.g.
        an invalid combo was hand-edited into config.json)."""
        self._stop_listener()

        def toggle():
            self._on_toggle()

        try:
            self._listener = GlobalHotKeys({self.hotkey: toggle})
            self._listener.start()
            return
        except Exception:
            log.warning("Failed to register hotkey %r; falling back to "
                        "default.", self.hotkey, exc_info=True)
            self._listener = None

        self.hotkey = DEFAULT_CONFIG["hotkey"]
        self.hotkey_display = DEFAULT_CONFIG["hotkey_display"]
        try:
            self._listener = GlobalHotKeys({self.hotkey: toggle})
            self._listener.start()
        except Exception:
            # Even the default hotkey couldn't be registered (e.g. an
            # OS-level permission issue). Degrade to "no global
            # hotkey" rather than letting this propagate and crash
            # the whole app at startup - the toolbar button still
            # works either way.
            log.error("Failed to register default hotkey %r; global "
                       "hotkey disabled for this session.", self.hotkey,
                       exc_info=True)
            self._listener = None

    def stop(self):
        self._stop_listener()

    def _stop_listener(self):
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None

    def capture_new_hotkey(self, parent_widget):
        """
        Opens the capture dialog modally. Returns True and updates
        self.hotkey/self.hotkey_display (and re-registers the listener)
        if the user picked a new one; returns False (listener is
        re-registered with the unchanged hotkey) if they cancelled.
        """
        self._stop_listener()

        dialog = HotkeyCaptureDialog(parent_widget)
        accepted = dialog.exec() and dialog.result_hotkey is not None

        if accepted:
            self.hotkey = dialog.result_hotkey
            self.hotkey_display = dialog.result_display

        self.start()
        return accepted