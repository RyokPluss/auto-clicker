# Publisher: ToshiroSky
# All rights reserved.

"""
record_playback_dialog.py

The "Record & Playback" window: lets the user record a sequence of
mouse moves/clicks/scrolls and key presses, then play that sequence
back (once, N times, or until stopped), and save/load recordings as
.json macro files.

Split out of auto_clicker_app.py the same way ClickSettingsPanel and
the tray/hotkey/settings controllers are: this widget owns the
record/playback UI and talks to RecordEngine/PlaybackEngine
(record_playback_engine.py), and the main window just owns *when* to
show it.

Recording behavior: while recording, this dialog hides itself (there's
nothing useful for it to show - the user is off clicking/typing
elsewhere on the screen) and pressing Esc anywhere ends the recording,
mirroring how PickLocationHelper in dialogs.py hands control to a
system-wide listener. The recording resumes/restores the dialog
automatically when Esc is pressed.
"""

import json
import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QDialog, QLabel, QPushButton, QRadioButton, QButtonGroup, QLineEdit,
    QGroupBox, QGridLayout, QHBoxLayout, QVBoxLayout, QMessageBox,
    QFileDialog,
)
from PyQt6.QtGui import QIntValidator

from utils.app_icon import get_record_icon_path, get_playback_icon_path
from config.config import get_macros_dir
from core.record_playback_engine import RecordEngine, PlaybackEngine
from utils.logging_setup import get_logger

log = get_logger("record_playback_dialog")

MACRO_FILE_FILTER = "Auto Clicker macro (*.json)"

# Bump this whenever the on-disk macro shape changes (new/renamed event
# fields, a different key encoding, etc). Saved files carry the version
# they were written with, so a future version of the app can tell a
# macro apart from an *older* format it may still know how to read
# from one it doesn't - rather than guessing from whatever keys happen
# to be present and silently misinterpreting or corrupting it.
MACRO_FORMAT_VERSION = 1

# Versions this build knows how to load. A single version today, but
# kept as a set/range check (not `== MACRO_FORMAT_VERSION`) so a later
# version can add older versions here once it knows how to migrate
# them, without changing the shape of this check.
_SUPPORTED_MACRO_VERSIONS = {1}


class _UnsupportedMacroVersion(Exception):
    """Raised internally by _on_load_clicked when a macro file's
    format_version isn't one this build knows how to read, so it can
    be given its own clear error message instead of falling into the
    generic 'couldn't load that file' path."""

    def __init__(self, version):
        super().__init__(f"unsupported macro format_version: {version!r}")
        self.version = version


class RecordPlaybackDialog(QDialog):
    def __init__(self, parent_window):
        super().__init__(parent_window)
        # Not modal: while recording, the user needs to freely
        # click/type anywhere on the screen (including back on the
        # main window), so this can't block input to everything else
        # the way HotkeyCaptureDialog's modal capture does.
        self.setWindowTitle("Record & Playback")
        self.setFixedWidth(380)

        self._parent_window = parent_window
        self._record_engine = RecordEngine()
        self._playback_engine = PlaybackEngine()
        self._events = []
        self._macro_path = None

        self._poll_timer = QTimer(self)
        self._poll_timer.setInterval(150)
        self._poll_timer.timeout.connect(self._poll_playback_state)

        self._build_ui()
        self._update_status()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        layout.addLayout(self._build_record_play_row())
        layout.addWidget(self._build_repeat_group())
        layout.addLayout(self._build_file_row())

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)

    def _build_record_play_row(self):
        row = QHBoxLayout()
        row.setSpacing(8)

        self.record_btn = QPushButton(" Record")
        self.play_btn = QPushButton(" Play")

        record_icon_path = get_record_icon_path()
        if record_icon_path:
            self.record_btn.setIcon(QIcon(record_icon_path))
        play_icon_path = get_playback_icon_path()
        if play_icon_path:
            self.play_btn.setIcon(QIcon(play_icon_path))

        for btn in (self.record_btn, self.play_btn):
            btn.setFixedHeight(34)

        self.record_btn.clicked.connect(self._on_record_clicked)
        self.play_btn.clicked.connect(self._on_play_clicked)

        row.addWidget(self.record_btn)
        row.addWidget(self.play_btn)
        return row

    def _build_repeat_group(self):
        group = QGroupBox("Playback repeat")
        grid = QGridLayout(group)
        grid.setContentsMargins(8, 8, 8, 8)
        grid.setVerticalSpacing(6)

        self.repeat_once_radio = QRadioButton("Once")
        self.repeat_count_radio = QRadioButton("Repeat")
        self.repeat_until_stopped_radio = QRadioButton("Repeat until stopped")
        self.repeat_once_radio.setChecked(True)

        self.repeat_button_group = QButtonGroup(self)
        for btn in (self.repeat_once_radio, self.repeat_count_radio,
                    self.repeat_until_stopped_radio):
            self.repeat_button_group.addButton(btn)

        self.repeat_count_edit = QLineEdit("10")
        self.repeat_count_edit.setFixedWidth(65)
        self.repeat_count_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.repeat_count_edit.setValidator(QIntValidator(1, 999999999))

        grid.addWidget(self.repeat_once_radio, 0, 0, 1, 3)
        grid.addWidget(self.repeat_count_radio, 1, 0)
        grid.addWidget(self.repeat_count_edit, 1, 1)
        grid.addWidget(QLabel("times"), 1, 2)
        grid.addWidget(self.repeat_until_stopped_radio, 2, 0, 1, 3)

        return group

    def _build_file_row(self):
        row = QHBoxLayout()
        row.setSpacing(8)

        self.save_btn = QPushButton("Save macro...")
        self.load_btn = QPushButton("Load macro...")
        self.save_btn.clicked.connect(self._on_save_clicked)
        self.load_btn.clicked.connect(self._on_load_clicked)

        row.addWidget(self.save_btn)
        row.addWidget(self.load_btn)
        return row

    # ------------------------------------------------------------------
    # Recording
    # ------------------------------------------------------------------
    def _on_record_clicked(self):
        if self._record_engine.is_recording():
            self._events = self._record_engine.stop()
            self._finish_recording()
            return

        if self._playback_engine.is_running():
            return  # Play/Record are mutually exclusive; button is disabled anyway.

        self.play_btn.setEnabled(False)
        self.record_btn.setText(" Stop recording (Esc)")

        # Nothing useful to show while the user is off clicking/typing
        # elsewhere on the screen - hide rather than minimize so it
        # doesn't leave a taskbar/tray entry of its own to manage.
        self.hide()
        self._record_engine.start(on_stop_requested=self._on_esc_pressed)

    def _on_esc_pressed(self):
        # Called from the keyboard listener thread (see
        # RecordEngine._on_key_press) - hop back onto the Qt thread
        # before touching any widgets.
        QTimer.singleShot(0, self._handle_recording_finished)

    def _handle_recording_finished(self):
        self._events = self._record_engine.get_events()
        self._finish_recording()

    def _finish_recording(self):
        self.show()
        self.raise_()
        self.activateWindow()
        self.record_btn.setText(" Record")
        self.play_btn.setEnabled(True)
        self._update_status()

    # ------------------------------------------------------------------
    # Playback
    # ------------------------------------------------------------------
    def _on_play_clicked(self):
        if self._playback_engine.is_running():
            self._playback_engine.stop()
            self._finish_playback()
            return

        if not self._events:
            QMessageBox.information(
                self, "Record & Playback",
                "There's nothing to play back yet. Record a sequence, "
                "or load a saved macro, first.",
            )
            return

        repeat_count = self._resolve_repeat_count()
        ok = self._playback_engine.start(self._events, repeat_count=repeat_count)
        if not ok:
            QMessageBox.warning(self, "Error", "Failed to start playback.")
            return

        self.record_btn.setEnabled(False)
        self.play_btn.setText(" Stop playback")
        self._poll_timer.start()
        self._update_status()

    def _resolve_repeat_count(self):
        if self.repeat_once_radio.isChecked():
            return 1
        if self.repeat_until_stopped_radio.isChecked():
            return -1
        try:
            return max(int(self.repeat_count_edit.text()), 1)
        except ValueError:
            return 1

    def _poll_playback_state(self):
        # Detect a finite repeat count finishing on its own, the same
        # way AutoClickerWindow polls ClickEngine.
        if not self._playback_engine.is_running():
            self._finish_playback()

    def _finish_playback(self):
        self._poll_timer.stop()
        self.record_btn.setEnabled(True)
        self.play_btn.setText(" Play")
        self._update_status()

    # ------------------------------------------------------------------
    # Save / load
    # ------------------------------------------------------------------
    def _on_save_clicked(self):
        if not self._events:
            QMessageBox.information(
                self, "Record & Playback", "There's nothing recorded to save yet.",
            )
            return

        default_dir = get_macros_dir()
        default_path = os.path.join(default_dir, self._macro_path or "macro.json")
        path, _ = QFileDialog.getSaveFileName(
            self, "Save macro", default_path, MACRO_FILE_FILTER,
        )
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(
                    {"format_version": MACRO_FORMAT_VERSION, "events": self._events},
                    f, indent=2,
                )
        except OSError:
            log.exception("Failed to save macro to %r.", path)
            QMessageBox.warning(self, "Error", f"Couldn't save the macro:\n{path}")
            return

        self._macro_path = path
        self._update_status()

    def _on_load_clicked(self):
        default_dir = get_macros_dir()
        path, _ = QFileDialog.getOpenFileName(
            self, "Load macro", default_dir, MACRO_FILE_FILTER,
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Older macro files (saved before format_version existed)
            # are the version-1 shape as-is, so a missing field defaults
            # to 1 rather than being rejected as unreadable.
            version = data.get("format_version", 1)
            if not isinstance(version, int) or version not in _SUPPORTED_MACRO_VERSIONS:
                raise _UnsupportedMacroVersion(version)
            events = data["events"]
            if not isinstance(events, list):
                raise ValueError("macro file's 'events' is not a list")
        except _UnsupportedMacroVersion as exc:
            log.warning(
                "Macro %r has format_version=%r, which this version of "
                "Auto Clicker doesn't support (supported: %s).",
                path, exc.version, sorted(_SUPPORTED_MACRO_VERSIONS),
            )
            QMessageBox.warning(
                self, "Unsupported macro version",
                f"This macro was saved in a format (version {exc.version}) "
                "that this version of Auto Clicker doesn't support.\n\n"
                "It was likely created by a newer version of the app. "
                "Update Auto Clicker, or re-record the macro, to use it.",
            )
            return
        except (OSError, ValueError, json.JSONDecodeError, KeyError):
            log.exception("Failed to load macro from %r.", path)
            QMessageBox.warning(
                self, "Error", f"Couldn't load that file as a macro:\n{path}",
            )
            return

        self._events = events
        self._macro_path = path
        self._update_status()

    # ------------------------------------------------------------------
    # Status label
    # ------------------------------------------------------------------
    def _update_status(self):
        if self._playback_engine.is_running():
            self.status_label.setText("Playing back...")
            return
        if self._record_engine.is_recording():
            self.status_label.setText(
                "Recording... click and type anywhere on screen. Press "
                "Esc when you're done."
            )
            return

        count = len(self._events)
        if count == 0:
            self.status_label.setText(
                "No macro recorded yet. Click Record, then click/type the "
                "actions you want to repeat, and press Esc to finish."
            )
        else:
            noun = "action" if count == 1 else "actions"
            self.status_label.setText(f"{count} {noun} recorded and ready to play.")

    # ------------------------------------------------------------------
    # Teardown
    # ------------------------------------------------------------------
    def closeEvent(self, event):
        if self._record_engine.is_recording():
            self._events = self._record_engine.stop()
        if self._playback_engine.is_running():
            self._playback_engine.stop()
        self._poll_timer.stop()
        super().closeEvent(event)