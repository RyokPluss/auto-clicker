# Publisher: ToshiroSky
# All rights reserved.

"""
click_settings_panel.py

The click-parameter form (interval / mouse button / click type / repeat
mode / cursor position) as its own QWidget, split out of
auto_clicker_app.py.

This widget owns nothing except its own fields: it doesn't know about
the click engine, config persistence, or hotkeys. It exposes:

- gather_params() / apply_params(data)   - read/write the click params
  ClickEngine.start()/update_params() expect (x, y, interval_ms,
  button, double_click, use_fixed_pos)
- gather_settings() / apply_settings(data) - read/write the full,
  string-based dict shape config.py persists (hours/mins/secs/ms as
  separate fields, repeat_mode/repeat_count, position_mode, etc.)
- settings_changed signal, emitted on any field edit a user is likely
  to want autosaved/live-pushed to the running engine. Distinguishing
  this from Qt's built-in per-widget signals keeps callers from having
  to know which specific widget maps to which config key.
- request_pick_location signal, emitted when the user clicks "Pick
  location" - the window is still responsible for actually running
  PickLocationHelper and calling apply_picked_location() with the
  result, since minimizing/restoring the window is a window-level
  concern, not a form concern.

Nothing here talks to Qt event sources outside itself except through
these two signals, so this widget is usable/testable without a
ClickEngine or a config.py-backed store at all.
"""

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QWidget, QGroupBox, QLabel, QComboBox, QRadioButton, QPushButton,
    QButtonGroup, QGridLayout, QHBoxLayout, QVBoxLayout, QLineEdit,
)


class ClickSettingsPanel(QWidget):
    # Emitted after any field a running engine or autosave should react
    # to changes (editingFinished on the numeric fields, combo/radio
    # toggles) - NOT emitted for every keystroke.
    settings_changed = pyqtSignal()

    # Emitted when the user clicks "Pick location"; the window handles
    # actually minimizing itself and running PickLocationHelper, then
    # calls apply_picked_location(x, y) with the result.
    request_pick_location = pyqtSignal()

    # Brief red outline shown on a numeric field when editingFinished
    # fires with invalid/empty text, so the correction is visible
    # instead of a hidden default silently taking its place elsewhere
    # (previously: the field could show "" while gather_params()/
    # gather_settings() quietly used 0 or a fallback behind the scenes).
    _INVALID_FLASH_STYLE = "border: 1px solid #d9534f;"
    _INVALID_FLASH_MS = 900

    def __init__(self, parent=None):
        super().__init__(parent)
        self._suppress_signal = False
        # edit -> last text that passed validation. Seeded per-field
        # as each edit is built (see _make_edit) and refreshed on every
        # valid edit / programmatic apply_settings() call.
        self._last_valid_text = {}
        self._build_ui()
        self._connect_signals()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(6)

        main_layout.addWidget(self._build_interval_group())

        mid_row = QHBoxLayout()
        mid_row.setContentsMargins(0, 0, 0, 0)
        mid_row.setSpacing(6)
        mid_row.addWidget(self._build_click_options_group(), 1)
        mid_row.addWidget(self._build_click_repeat_group(), 1)
        main_layout.addLayout(mid_row)

        main_layout.addWidget(self._build_cursor_group())

    def _make_edit(self, text, maximum, width=45):
        edit = QLineEdit(text)
        edit.setFixedWidth(width)
        edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        edit.setValidator(QIntValidator(0, maximum))
        self._last_valid_text[edit] = text
        return edit

    def _build_interval_group(self):
        group = QGroupBox("Click interval")
        grid = QGridLayout(group)
        grid.setContentsMargins(8, 8, 8, 8)
        grid.setHorizontalSpacing(4)

        self.hours_edit = self._make_edit("0", 999, 45)
        self.mins_edit = self._make_edit("0", 59, 45)
        self.secs_edit = self._make_edit("0", 59, 45)
        self.ms_edit = self._make_edit("100", 999, 50)

        grid.addWidget(self.hours_edit, 0, 0)
        grid.addWidget(QLabel("hours"), 0, 1)
        grid.addWidget(self.mins_edit, 0, 2)
        grid.addWidget(QLabel("mins"), 0, 3)
        grid.addWidget(self.secs_edit, 0, 4)
        grid.addWidget(QLabel("secs"), 0, 5)
        grid.addWidget(self.ms_edit, 0, 6)
        grid.addWidget(QLabel("milliseconds"), 0, 7)

        return group

    def _build_click_options_group(self):
        group = QGroupBox("Click options")
        layout = QGridLayout(group)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setVerticalSpacing(6)

        layout.addWidget(QLabel("Mouse button:"), 0, 0)
        self.mouse_button_combo = QComboBox()
        self.mouse_button_combo.addItems(["Left", "Right", "Middle"])
        layout.addWidget(self.mouse_button_combo, 0, 1)

        layout.addWidget(QLabel("Click type:"), 1, 0)
        self.click_type_combo = QComboBox()
        self.click_type_combo.addItems(["Single", "Double"])
        layout.addWidget(self.click_type_combo, 1, 1)

        return group

    def _build_click_repeat_group(self):
        group = QGroupBox("Click repeat")
        layout = QGridLayout(group)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setVerticalSpacing(6)

        self.repeat_radio = QRadioButton("Repeat")
        self.repeat_until_stopped_radio = QRadioButton("Repeat until stopped")
        self.repeat_until_stopped_radio.setChecked(True)

        self.repeat_group = QButtonGroup(self)
        self.repeat_group.addButton(self.repeat_radio)
        self.repeat_group.addButton(self.repeat_until_stopped_radio)

        self.repeat_count_edit = self._make_edit("1", 999999, 65)

        layout.addWidget(self.repeat_radio, 0, 0)
        layout.addWidget(self.repeat_count_edit, 0, 1)
        layout.addWidget(QLabel("times"), 0, 2)
        layout.addWidget(self.repeat_until_stopped_radio, 1, 0, 1, 3)

        return group

    def _build_cursor_group(self):
        group = QGroupBox("Cursor position")
        layout = QHBoxLayout(group)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        self.current_location_radio = QRadioButton("Current location")
        self.pick_location_radio = QRadioButton("")
        self.current_location_radio.setChecked(True)

        self.cursor_group = QButtonGroup(self)
        self.cursor_group.addButton(self.current_location_radio)
        self.cursor_group.addButton(self.pick_location_radio)

        self.pick_location_btn = QPushButton("Pick location")
        self.pick_location_btn.clicked.connect(self._on_pick_location_clicked)

        self.x_edit = self._make_edit("0", 100000, 45)
        self.y_edit = self._make_edit("0", 100000, 45)

        layout.addWidget(self.current_location_radio)
        layout.addWidget(self.pick_location_radio)
        layout.addWidget(self.pick_location_btn)
        layout.addWidget(QLabel("X"))
        layout.addWidget(self.x_edit)
        layout.addWidget(QLabel("Y"))
        layout.addWidget(self.y_edit)
        layout.addStretch(1)

        return group

    def _connect_signals(self):
        for edit in (
            self.hours_edit, self.mins_edit, self.secs_edit, self.ms_edit,
            self.repeat_count_edit, self.x_edit, self.y_edit,
        ):
            edit.editingFinished.connect(lambda e=edit: self._sanitize_edit(e))

        self.mouse_button_combo.currentIndexChanged.connect(self._emit_changed)
        self.click_type_combo.currentIndexChanged.connect(self._emit_changed)

        self.repeat_radio.toggled.connect(self._emit_changed)
        self.repeat_until_stopped_radio.toggled.connect(self._emit_changed)
        self.current_location_radio.toggled.connect(self._emit_changed)
        self.pick_location_radio.toggled.connect(self._emit_changed)

    def _sanitize_edit(self, edit):
        """editingFinished handler for numeric fields.

        QIntValidator blocks most garbage as it's typed, but a field
        left empty (user selected-all + deleted, or backspaced
        everything) still passes through as "" once focus leaves it.
        Previously that empty/invalid text just sat there displayed
        while _val()'s except-ValueError fallback quietly used 0 (or
        1/1000 depending on the call site) internally - so what the
        user saw and what was actually in effect could silently
        diverge. Now: invalid text is reverted to the last value that
        *did* validate, with a brief red flash so the correction is
        visible instead of invisible.
        """
        text = edit.text()
        try:
            int(text)
            valid = text != ""
        except ValueError:
            valid = False

        if valid:
            self._last_valid_text[edit] = text
        else:
            edit.setText(self._last_valid_text.get(edit, "0"))
            edit.setStyleSheet(self._INVALID_FLASH_STYLE)
            edit.setToolTip("That value wasn't valid, so it's been reset to the last value used.")
            QTimer.singleShot(self._INVALID_FLASH_MS, lambda e=edit: (e.setStyleSheet(""), e.setToolTip("")))

        self._emit_changed()

    def _emit_changed(self):
        if not self._suppress_signal:
            self.settings_changed.emit()

    def _on_pick_location_clicked(self):
        self.pick_location_radio.setChecked(True)
        self.request_pick_location.emit()

    # ------------------------------------------------------------------
    # Reading values
    # ------------------------------------------------------------------
    @staticmethod
    def _val(edit, default=0):
        try:
            return int(edit.text())
        except ValueError:
            return default

    def gather_params(self):
        """Params in the shape ClickEngine.start()/update_params() expect."""
        hours = self._val(self.hours_edit)
        mins = self._val(self.mins_edit)
        secs = self._val(self.secs_edit)
        ms = self._val(self.ms_edit)
        interval_ms = (hours * 3600 + mins * 60 + secs) * 1000 + ms

        return {
            "x": self._val(self.x_edit),
            "y": self._val(self.y_edit),
            "interval_ms": max(interval_ms, 0),
            "button": self.mouse_button_combo.currentText(),
            "double_click": self.click_type_combo.currentText() == "Double",
            "use_fixed_pos": self.pick_location_radio.isChecked(),
        }

    def repeat_count(self, default=1):
        """-1 for "until stopped", else the fixed repeat count entered."""
        if self.repeat_until_stopped_radio.isChecked():
            return -1
        return self._val(self.repeat_count_edit, default)

    def apply_picked_location(self, x, y):
        self.x_edit.setText(str(x))
        self.y_edit.setText(str(y))
        self.settings_changed.emit()

    # ------------------------------------------------------------------
    # Persistence (the string-based shape config.py stores)
    # ------------------------------------------------------------------
    def gather_settings(self):
        return {
            "hours": self.hours_edit.text(),
            "mins": self.mins_edit.text(),
            "secs": self.secs_edit.text(),
            "ms": self.ms_edit.text(),
            "mouse_button": self.mouse_button_combo.currentText(),
            "click_type": self.click_type_combo.currentText(),
            "repeat_mode": 'repeat_count' if self.repeat_radio.isChecked() else 'until_stopped',
            "repeat_count": self.repeat_count_edit.text(),
            "position_mode": 'fixed' if self.pick_location_radio.isChecked() else 'current',
            "x": self.x_edit.text(),
            "y": self.y_edit.text(),
        }

    def apply_settings(self, data):
        """Loads persisted values without re-triggering settings_changed
        (the caller just loaded these from disk; echoing them straight
        back into an autosave would be pointless, and for the
        live-engine-push case there's no engine running yet anyway)."""
        self._suppress_signal = True
        try:
            self.hours_edit.setText(str(data.get("hours", "0")))
            self.mins_edit.setText(str(data.get("mins", "0")))
            self.secs_edit.setText(str(data.get("secs", "0")))
            self.ms_edit.setText(str(data.get("ms", "100")))

            idx = self.mouse_button_combo.findText(data.get("mouse_button", "Left"))
            self.mouse_button_combo.setCurrentIndex(idx if idx >= 0 else 0)

            idx = self.click_type_combo.findText(data.get("click_type", "Single"))
            self.click_type_combo.setCurrentIndex(idx if idx >= 0 else 0)

            if data.get("repeat_mode", "until_stopped") == "repeat_count":
                self.repeat_radio.setChecked(True)
            else:
                self.repeat_until_stopped_radio.setChecked(True)
            self.repeat_count_edit.setText(str(data.get("repeat_count", "1")))

            if data.get("position_mode", "current") == "fixed":
                self.pick_location_radio.setChecked(True)
            else:
                self.current_location_radio.setChecked(True)
            self.x_edit.setText(str(data.get("x", "0")))
            self.y_edit.setText(str(data.get("y", "0")))

            for edit in (
                self.hours_edit, self.mins_edit, self.secs_edit, self.ms_edit,
                self.repeat_count_edit, self.x_edit, self.y_edit,
            ):
                self._last_valid_text[edit] = edit.text()
        finally:
            self._suppress_signal = False