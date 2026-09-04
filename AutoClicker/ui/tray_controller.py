# Publisher: ToshiroSky
# All rights reserved.

"""
tray_controller.py

Everything about the system tray icon/menu, plus the "minimize to tray
vs. taskbar" window-state chrome that goes along with it. Split out of
auto_clicker_app.py.

This owns the QSystemTrayIcon itself and the first-run "where do you
want to minimize to?" dialog/preference, but deliberately does NOT own
click-engine state or settings persistence - it only calls back into
the window for those (via the callbacks passed to __init__) so this
module stays a pure "tray + minimize" concern.
"""

from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor, QBrush, QPen
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu

from utils.app_icon import get_icon_path
from ui.dialogs import MinimizeChoiceDialog


class TrayController:
    """
    Usage (from AutoClickerWindow):

        tray = TrayController(
            window=self,
            app_title="Auto Clicker 2.0",
            on_about=self._show_about,
            on_minimize_preference_changed=self._save_settings,
        )
        tray.set_minimize_preference(loaded_pref)
        tray.build()
        ...
        # forward the window's changeEvent/closeEvent into the controller:
        tray.handle_change_event(event)
        tray.hide()  # in closeEvent, before quitting
    """

    def __init__(self, window, app_title, on_about,
                 on_minimize_preference_changed=None):
        self._window = window
        self._app_title = app_title
        self._on_about = on_about
        self._on_minimize_preference_changed = on_minimize_preference_changed

        self.minimize_preference = None  # None | 'tray' | 'taskbar'
        self._minimize_dialog_open = False
        self._handling_minimize = False

        self.tray_icon = None

    def set_minimize_preference(self, preference):
        """Call after loading saved settings, before build()."""
        self.minimize_preference = preference

    # ------------------------------------------------------------------
    # Tray icon construction
    # ------------------------------------------------------------------
    def build(self):
        w = self._window
        self.tray_icon = QSystemTrayIcon(self._make_tray_icon(), w)
        self.tray_icon.setToolTip(self._app_title)

        tray_menu = QMenu()

        show_action = QAction("Show/Hide", w)
        show_action.triggered.connect(self._toggle_visibility)
        tray_menu.addAction(show_action)

        tray_menu.addSeparator()

        about_action = QAction("About", w)
        about_action.triggered.connect(self._on_about)
        tray_menu.addAction(about_action)

        tray_menu.addSeparator()

        exit_action = QAction("Exit", w)
        exit_action.triggered.connect(w.close)
        tray_menu.addAction(exit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    @classmethod
    def _make_tray_icon(cls):
        # Prefer the real app icon (assets/icons/icon.png) so the tray
        # matches the window/taskbar icon on every platform; only fall
        # back to the hand-drawn placeholder dot if that asset is
        # somehow missing (e.g. a stripped-down dev checkout).
        icon_path = get_icon_path()
        if icon_path:
            return QIcon(icon_path)
        return cls._make_tray_pixmap()

    @staticmethod
    def _make_tray_pixmap():
        size = 32
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(QColor(0, 120, 215)))
        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.drawEllipse(2, 2, size - 4, size - 4)
        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.drawLine(size // 2, 6, size // 2, size // 2)
        painter.drawLine(size // 2, size // 2, size - 8, size // 2)
        painter.end()

        return QIcon(pixmap)

    def hide(self):
        if self.tray_icon is not None:
            self.tray_icon.hide()

    # ------------------------------------------------------------------
    # Show/hide/restore
    # ------------------------------------------------------------------
    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.restore_from_tray()

    def _toggle_visibility(self):
        w = self._window
        if w.isVisible():
            self.handle_minimize_request()
        else:
            self.restore_from_tray()

    def restore_from_tray(self):
        w = self._window
        w.showNormal()
        w.raise_()
        w.activateWindow()

    # ------------------------------------------------------------------
    # Minimize handling - call these from the window's changeEvent/closeEvent
    # ------------------------------------------------------------------
    def handle_change_event(self, event):
        w = self._window
        if (event.type() == QEvent.Type.WindowStateChange
                and w.isMinimized()
                and not self._handling_minimize):
            self._handling_minimize = True
            try:
                self.handle_minimize_request()
            finally:
                self._handling_minimize = False

    def handle_minimize_request(self):
        if self._minimize_dialog_open:
            return

        pref = self.minimize_preference
        if pref in ('tray', 'taskbar'):
            self._apply_minimize_preference(pref)
            return

        w = self._window
        w.setWindowState(Qt.WindowState.WindowNoState)
        w.raise_()
        w.activateWindow()
        self._show_minimize_choice_dialog()

    def _show_minimize_choice_dialog(self):
        w = self._window
        self._minimize_dialog_open = True
        try:
            dialog = MinimizeChoiceDialog(w)
            dialog.adjustSize()

            parent_center = w.geometry().center()
            dialog.move(
                parent_center.x() - dialog.width() // 2,
                parent_center.y() - dialog.height() // 2,
            )

            result = dialog.exec()

            if result and dialog.choice:
                choice = dialog.choice
                if dialog.remember_checked:
                    self.minimize_preference = choice
                    if self._on_minimize_preference_changed:
                        self._on_minimize_preference_changed()
                self._apply_minimize_preference(choice)
        finally:
            self._minimize_dialog_open = False

    def _apply_minimize_preference(self, choice):
        if choice == 'tray':
            self._minimize_to_tray()
        else:
            self._minimize_to_taskbar()

    def _minimize_to_tray(self):
        w = self._window
        w.hide()
        if self.tray_icon.isVisible():
            self.tray_icon.showMessage(
                self._app_title,
                "Still running in the system tray. Double-click the icon to restore.",
                QSystemTrayIcon.MessageIcon.Information,
                2000,
            )

    def _minimize_to_taskbar(self):
        self._window.showMinimized()
