# Publisher: ToshiroSky
# All rights reserved.

"""
dialogs.py

Standalone dialogs and small QObject helpers used by the main window:
- PickLocationHelper: one-shot global mouse-click listener for "pick a
  screen position" (used by the fixed-position click target picker).
- HotkeyCaptureDialog: captures a single hotkey combo (function key,
  digit, or modifier+key) from the keyboard for the "set hotkey" flow.
- MinimizeChoiceDialog: first-time "minimize to tray or taskbar?"
  prompt, with an optional "remember my choice" checkbox.

Split out of auto_clicker_app.py so the main window file only contains
the main window itself.
"""

from PyQt6.QtCore import Qt, QObject, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QLabel, QPushButton, QCheckBox, QHBoxLayout, QVBoxLayout,
)
from pynput.mouse import Button, Listener as MouseListener
from pynput.keyboard import Listener as KeyboardListener, Key, KeyCode


# ----------------------------------------------------------------------------
# Helper: listens for a single mouse click anywhere on screen
# ----------------------------------------------------------------------------
class PickLocationHelper(QObject):
    picked = pyqtSignal(int, int)

    def start(self):
        self._listener = MouseListener(on_click=self._on_click)
        self._listener.start()

    def _on_click(self, x, y, button, pressed):
        if pressed and button == Button.left:
            self.picked.emit(int(x), int(y))
            return False


# ----------------------------------------------------------------------------
# Custom hotkey picker dialog
# ----------------------------------------------------------------------------
class HotkeyCaptureDialog(QDialog):
    hotkey_picked = pyqtSignal(str, str)
    hotkey_rejected = pyqtSignal(str)

    _FUNCTION_KEYS = {f"f{i}" for i in range(1, 13)}
    _DIGIT_CHARS = set("0123456789")
    _NUMPAD_DIGIT_VKS = set(range(96, 106))

    _MODIFIER_NAMES = {
        Key.ctrl_l: "ctrl", Key.ctrl_r: "ctrl",
        Key.alt_l: "alt", Key.alt_r: "alt", Key.alt_gr: "alt",
        Key.shift_l: "shift", Key.shift_r: "shift",
    }
    if hasattr(Key, "cmd_l"):
        _MODIFIER_NAMES[Key.cmd_l] = "cmd"
    if hasattr(Key, "cmd_r"):
        _MODIFIER_NAMES[Key.cmd_r] = "cmd"

    _MODIFIER_ORDER = ["ctrl", "alt", "shift", "cmd"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hotkey setting")
        self.setModal(True)
        self.setFixedSize(340, 130)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        self.label = QLabel(
            "Press a Function key (F1-F12) or a Digit (0-9), or hold a "
            "modifier (Ctrl/Alt/Shift) and press a key."
        )
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setWordWrap(True)
        layout.addWidget(self.label)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn)

        self.result_hotkey = None
        self.result_display = None

        self._listener = None
        self._held_modifiers = set()

        self.hotkey_picked.connect(self._on_hotkey_picked)
        self.hotkey_rejected.connect(self._on_hotkey_rejected)

    def showEvent(self, event):
        super().showEvent(event)
        self._held_modifiers = set()
        self._listener = KeyboardListener(
            on_press=self._on_press, on_release=self._on_release
        )
        self._listener.start()

    def reject(self):
        self._stop_listener()
        super().reject()

    def closeEvent(self, event):
        self._stop_listener()
        super().closeEvent(event)

    def _stop_listener(self):
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None

    def _on_press(self, key):
        modifier_name = self._MODIFIER_NAMES.get(key)
        if modifier_name is not None:
            self._held_modifiers.add(modifier_name)
            return

        pynput_str, display_str = self._resolve_hotkey(key)
        if pynput_str is None:
            self.hotkey_rejected.emit(
                "That key isn't allowed on its own. Use F1-F12, a Digit "
                "(0-9), or hold Ctrl/Alt/Shift and press a key."
            )
            return

        self.hotkey_picked.emit(pynput_str, display_str)
        return False

    def _on_release(self, key):
        modifier_name = self._MODIFIER_NAMES.get(key)
        if modifier_name is not None:
            self._held_modifiers.discard(modifier_name)

    def _digit_char(self, key):
        if isinstance(key, KeyCode):
            if key.char and key.char in self._DIGIT_CHARS:
                return key.char
            vk = getattr(key, "vk", None)
            if vk in self._NUMPAD_DIGIT_VKS:
                return str(vk - 96)
        return None

    def _resolve_hotkey(self, key):
        if isinstance(key, Key) and key.name in self._FUNCTION_KEYS:
            return self._build_combo(key.name, key.name.upper())

        digit = self._digit_char(key)
        if digit is not None:
            return self._build_combo(digit, digit)

        if not self._held_modifiers:
            return None, None

        if isinstance(key, KeyCode):
            if not key.char:
                return None, None
            base_key = key.char.lower()
            base_display = key.char.upper()
        elif isinstance(key, Key):
            base_key = f"<{key.name}>"
            base_display = key.name.replace('_', ' ').upper()
        else:
            return None, None

        return self._build_combo(base_key, base_display)

    def _build_combo(self, base_key, base_display):
        ordered_mods = [m for m in self._MODIFIER_ORDER if m in self._held_modifiers]
        pynput_parts = [f"<{m}>" for m in ordered_mods]
        display_parts = [m.capitalize() for m in ordered_mods]

        pynput_parts.append(base_key)
        display_parts.append(base_display)

        pynput_str = "+".join(pynput_parts)
        display_str = "+".join(display_parts)
        return pynput_str, display_str

    def _on_hotkey_picked(self, pynput_str, display_str):
        self.result_hotkey = pynput_str
        self.result_display = display_str
        self._stop_listener()
        self.accept()

    def _on_hotkey_rejected(self, message):
        self.label.setText(message)


# ----------------------------------------------------------------------------
# First-time minimize behavior chooser
# ----------------------------------------------------------------------------
class MinimizeChoiceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Minimize Auto Clicker")
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setFixedWidth(360)

        self.choice = None
        self.remember_checked = True

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        message = QLabel("Where would you like to minimize the app?")
        message.setWordWrap(True)
        layout.addWidget(message)

        self.remember_checkbox = QCheckBox("Remember my choice")
        self.remember_checkbox.setChecked(True)
        layout.addWidget(self.remember_checkbox)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.tray_btn = QPushButton("System Tray")
        self.taskbar_btn = QPushButton("Taskbar")
        self.tray_btn.clicked.connect(self._choose_tray)
        self.taskbar_btn.clicked.connect(self._choose_taskbar)

        btn_row.addWidget(self.tray_btn)
        btn_row.addWidget(self.taskbar_btn)
        layout.addLayout(btn_row)

    def _choose_tray(self):
        self.choice = 'tray'
        self.remember_checked = self.remember_checkbox.isChecked()
        self.accept()

    def _choose_taskbar(self):
        self.choice = 'taskbar'
        self.remember_checked = self.remember_checkbox.isChecked()
        self.accept()