# Publisher: ToshiroSky
# All rights reserved.

import sys

from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QGridLayout, QVBoxLayout,
    QMessageBox, QStyleFactory,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon

from utils.app_icon import get_icon_path
from ui.click_settings_panel import ClickSettingsPanel
from core.settings_controller import SettingsController
from core.hotkey_controller import HotkeyController
from ui.tray_controller import TrayController
from ui.dialogs import PickLocationHelper
from utils.logging_setup import setup_logging, get_logger
from core.single_instance import SingleInstanceGuard
from core.screen_utils import is_point_on_any_screen

APP_TITLE = "Auto Clicker 2.0"
APP_VERSION = "2.0.0"

log = get_logger("window")


class AutoClickerWindow(QWidget):
    """
    Composition root: builds the click-parameter form, the click
    engine, and the tray/hotkey/settings controllers, then wires
    their signals together. Owns the one thing that's genuinely core to
    "being the auto-clicker window" - starting/stopping the click
    engine and reflecting that in the UI - and delegates everything
    else (tray, hotkeys, settings persistence) to the controllers in
    their own modules.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Paused - {APP_TITLE}")

        flags = (
            Qt.WindowType.WindowCloseButtonHint
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.MSWindowsFixedSizeDialogHint
        )
        self.setWindowFlags(flags)

        self.click_engine = None
        self._engine_load_error = None

        # Poll timer: the engine's background thread has no Qt signal,
        # so we poll briefly to notice when a finite repeat-count run
        # finishes on its own.
        self._poll_timer = QTimer(self)
        self._poll_timer.setInterval(100)
        self._poll_timer.timeout.connect(self._poll_engine_state)

        self.pick_helper = None
        self.record_playback_dialog = None

        # --- Controllers ---
        self.click_panel = ClickSettingsPanel(self)
        self.click_panel.settings_changed.connect(self._on_settings_changed)
        self.click_panel.request_pick_location.connect(self._on_pick_location)

        self.settings = SettingsController(self.click_panel)

        self.hotkeys = HotkeyController(on_toggle=self._toggle_clicking)

        self.tray = TrayController(
            window=self,
            app_title=APP_TITLE,
            on_about=self._show_about,
            on_minimize_preference_changed=self._save_settings,
        )

        self._build_ui()
        self.tray.build()

        self._load_settings()
        self.hotkeys.start()

        self.setMinimumWidth(440)
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        main_layout.addWidget(self.click_panel)
        main_layout.addLayout(self._build_action_buttons())

    def _build_action_buttons(self):
        grid = QGridLayout()
        grid.setContentsMargins(0, 4, 0, 0)
        grid.setSpacing(6)

        self.start_btn = QPushButton(f"Start ({self.hotkeys.hotkey_display})")
        self.stop_btn = QPushButton(f"Stop ({self.hotkeys.hotkey_display})")
        self.stop_btn.setEnabled(False)
        self.hotkey_btn = QPushButton("Hotkey setting")
        self.record_btn = QPushButton("Record && Playback")

        for btn in (self.start_btn, self.stop_btn, self.hotkey_btn, self.record_btn):
            btn.setFixedHeight(30)

        self.start_btn.clicked.connect(self.start_clicking)
        self.stop_btn.clicked.connect(self.stop_clicking)
        self.hotkey_btn.clicked.connect(self._on_hotkey_setting)
        self.record_btn.clicked.connect(self._on_record_playback)

        grid.addWidget(self.start_btn, 0, 0)
        grid.addWidget(self.stop_btn, 0, 1)
        grid.addWidget(self.hotkey_btn, 1, 0)
        grid.addWidget(self.record_btn, 1, 1)
        return grid

    def _warn_engine_unavailable(self):
        QMessageBox.warning(
            self, "Click engine unavailable",
            f"The click engine could not be started:\n\n"
            f"{self._engine_load_error}"
        )

    def _warn_position_off_screen(self, x, y):
        QMessageBox.warning(
            self, "Click position off-screen",
            f"The saved fixed click position ({x}, {y}) isn't on any "
            "currently connected monitor.\n\n"
            "This can happen if a display was disconnected, or its "
            "resolution/arrangement changed since this position was "
            "picked.\n\n"
            "Use \"Pick location\" to choose a new position before "
            "starting.",
        )

    def _ensure_click_engine(self):
        """Create the input controller only when clicking is first requested."""
        if self.click_engine is not None:
            return True
        if self._engine_load_error is not None:
            return False
        try:
            # Keep the mouse-controller backend and its resources out of the
            # idle application's startup footprint.
            from core.click_engine import ClickEngine, ClickEngineError
        except ImportError as exc:
            self._engine_load_error = str(exc)
            return False
        try:
            self.click_engine = ClickEngine()
            return True
        except ClickEngineError as exc:
            self._engine_load_error = str(exc)
            return False

    # ------------------------------------------------------------------
    # Hotkey handling
    # ------------------------------------------------------------------
    def _toggle_clicking(self):
        # Runs on the pynput listener thread; hop back onto the Qt
        # thread before touching any widgets.
        running = self.click_engine.is_running() if self.click_engine else False
        if running:
            QTimer.singleShot(0, self.stop_clicking)
        else:
            QTimer.singleShot(0, self.start_clicking)

    def _on_hotkey_setting(self):
        if self.hotkeys.capture_new_hotkey(self):
            self.start_btn.setText(f"Start ({self.hotkeys.hotkey_display})")
            self.stop_btn.setText(f"Stop ({self.hotkeys.hotkey_display})")
            self._save_settings()

    # ------------------------------------------------------------------
    # Clicking control
    # ------------------------------------------------------------------
    def start_clicking(self):
        if not self._ensure_click_engine():
            self._warn_engine_unavailable()
            return
        if self.click_engine.is_running():
            return

        params = self.click_panel.gather_params()

        if params["use_fixed_pos"] and not is_point_on_any_screen(params["x"], params["y"]):
            self._warn_position_off_screen(params["x"], params["y"])
            return

        repeat_count = self.click_panel.repeat_count()

        ok = self.click_engine.start(
            x=params["x"], y=params["y"], interval_ms=params["interval_ms"],
            button=params["button"], double_click=params["double_click"],
            use_fixed_pos=params["use_fixed_pos"], repeat_count=repeat_count,
        )
        if not ok:
            QMessageBox.warning(self, "Error", "Failed to start the click engine.")
            return

        self.setWindowTitle(f"Running - {APP_TITLE}")
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self._poll_timer.start()

    def stop_clicking(self):
        if self.click_engine is not None:
            self.click_engine.stop()
        self._reset_ui_stopped()

    def _poll_engine_state(self):
        # Detect a finite-count run finishing on its own (not via Stop button).
        if (self.click_engine is not None and self.stop_btn.isEnabled()
                and not self.click_engine.is_running()):
            self._reset_ui_stopped()

    def _reset_ui_stopped(self):
        self._poll_timer.stop()
        self.setWindowTitle(f"Stopped - {APP_TITLE}")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def _on_settings_changed(self):
        self._save_settings()
        self._push_live_update()

    def _push_live_update(self):
        """Push current UI values to the engine while it's running, so
        changing interval/position/button mid-click takes effect
        immediately instead of requiring a Stop/Start."""
        if self.click_engine is None or not self.click_engine.is_running():
            return

        params = self.click_panel.gather_params()

        if params["use_fixed_pos"] and not is_point_on_any_screen(params["x"], params["y"]):
            # Don't silently start clicking a now-invalid position on a
            # display that's no longer there - leave the engine on its
            # last-known-good params and let the user notice via the
            # warning that setting a fixed position while stopped
            # already gives (start_clicking / _warn_position_off_screen).
            log.warning(
                "Skipping live param push: fixed position (%s, %s) "
                "isn't on any currently connected monitor.", params["x"], params["y"],
            )
            return

        self.click_engine.update_params(**params)

    def _on_pick_location(self):
        self.showMinimized()
        self.pick_helper = PickLocationHelper()
        self.pick_helper.picked.connect(self._on_location_picked)
        self.pick_helper.start()

    def _on_location_picked(self, x, y):
        self.click_panel.apply_picked_location(x, y)
        self.showNormal()
        self.activateWindow()

    # ------------------------------------------------------------------
    # Record / playback dialog
    # ------------------------------------------------------------------
    def _on_record_playback(self):
        if self.record_playback_dialog is None:
            # The macro recorder imports its own engines and controllers.
            # Keep that feature out of the normal startup memory footprint
            # until the user explicitly opens Record & Playback.
            from ui.record_playback_dialog import RecordPlaybackDialog
            self.record_playback_dialog = RecordPlaybackDialog(self)
            self.record_playback_dialog.destroyed.connect(
                lambda: setattr(self, "record_playback_dialog", None)
            )
        self.record_playback_dialog.show()
        self.record_playback_dialog.raise_()
        self.record_playback_dialog.activateWindow()

    # ------------------------------------------------------------------
    # Settings persistence
    # ------------------------------------------------------------------
    def _load_settings(self):
        data = self.settings.load()
        self.hotkeys.set_hotkey(data.get("hotkey"), data.get("hotkey_display"))
        self.tray.set_minimize_preference(data.get("minimize_to_tray_preference"))

    def _save_settings(self):
        self.settings.save(extra={
            "hotkey": self.hotkeys.hotkey,
            "hotkey_display": self.hotkeys.hotkey_display,
            "minimize_to_tray_preference": self.tray.minimize_preference,
        })

    # ------------------------------------------------------------------
    # About
    # ------------------------------------------------------------------
    def _show_about(self):
        dialog = QMessageBox(self)
        dialog.setWindowTitle(f"About {APP_TITLE}")
        dialog.setIcon(QMessageBox.Icon.Information)
        dialog.setText(f"{APP_TITLE}\nVersion {APP_VERSION} · Windows")
        dialog.setInformativeText(
            "A desktop tool for automated mouse clicking and recorded input playback."
        )
        dialog.setDetailedText(
            "Features\n"
            "• Configure the click interval, mouse button, click type, repeat mode, "
            "and cursor position.\n"
            "• Start or stop clicking with the global F6 hotkey by default.\n"
            "• Minimize to the system tray and keep settings automatically saved.\n"
            "• Record and replay cursor movement, mouse clicks, scrolling, and keyboard input.\n"
            "• Save and load recorded macros as local JSON files.\n\n"
            "Privacy & connectivity\n"
            "• Works offline; the application does not send your data to the internet.\n"
            "• Settings, logs, and macro files stay on this computer.\n\n"
            "Tip\n"
            "Open Record & Playback to create a macro. Press Esc to finish recording."
        )
        dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
        dialog.exec()

    # ------------------------------------------------------------------
    # Window state / close / minimize handling
    # ------------------------------------------------------------------
    def changeEvent(self, event):
        # Qt can deliver a changeEvent synchronously from within __init__
        # (e.g. as a side effect of setWindowFlags(), before self.tray
        # is constructed) - guard against that rather than assuming
        # self.tray always exists by the time this fires.
        tray = getattr(self, "tray", None)
        if tray is not None:
            tray.handle_change_event(event)
        super().changeEvent(event)

    def closeEvent(self, event):
        if self.record_playback_dialog is not None:
            self.record_playback_dialog.close()
        if self.click_engine is not None and self.click_engine.is_running():
            self.click_engine.stop()
        self.hotkeys.stop()
        self._save_settings()
        self.tray.hide()
        super().closeEvent(event)
        event.accept()
        QApplication.instance().quit()


def main():
    setup_logging()
    log = get_logger("app")

    app = QApplication(sys.argv)
    # Not required by app_paths.get_app_dir() (it deliberately uses
    # GenericConfigLocation, which doesn't depend on these), but other
    # Qt subsystems (QSettings, native "About"/taskbar grouping, etc.)
    # expect these to be set, so set them for good measure.
    app.setOrganizationName("ToshiroSky")
    app.setApplicationName(APP_TITLE)

    # App-wide icon: picked up by the taskbar and Alt-Tab from the
    # QApplication instance.
    icon_path = get_icon_path()
    if icon_path:
        app.setWindowIcon(QIcon(icon_path))

    # 'windows11' gives the native Win11 (Mica/rounded-corner) look and is
    # only available with Qt 6.6+. 'windowsvista' is the older native
    # fallback for Qt < 6.6. 'Fusion' is bundled with Qt as a last resort
    # if neither native style is available.
    available_styles = {s.lower() for s in QStyleFactory.keys()}
    if 'windows11' in available_styles:
        app.setStyle('windows11')
    elif 'windowsvista' in available_styles:
        app.setStyle('windowsvista')
    elif 'fusion' in available_styles:
        app.setStyle('Fusion')

    # Must happen before creating the window: if another copy of the
    # app is already running, this launch's entire job is to tell that
    # instance to come to the foreground and then get out of the way -
    # it should never get as far as building its own window, tray
    # icon, hotkey listener, etc., all of which would otherwise happily
    # coexist with the first instance's and cause duplicate/conflicting
    # global hotkeys, two tray icons, etc.
    instance_guard = SingleInstanceGuard()
    if not instance_guard.try_acquire():
        log.info("Auto Clicker is already running; bringing that window "
                  "to the front instead of starting a second instance.")
        instance_guard.notify_running_instance()
        sys.exit(0)

    window = AutoClickerWindow()
    window.show()
    # A later launch attempt (see above) signals here instead of ever
    # building a window of its own.
    instance_guard.activation_requested.connect(window.tray.restore_from_tray)

    exit_code = app.exec()
    instance_guard.release()
    log.info("Auto Clicker shutting down (exit code %s).", exit_code)
    sys.exit(exit_code)