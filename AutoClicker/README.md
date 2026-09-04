<div align="center">

# 🖱️ Auto Clicker 2.0

**A fast, lightweight, Windows-native auto-clicker with macro recording — built with PyQt6.**

![Platform](https://img.shields.io/badge/platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/UI-PyQt6-41CD52?style=flat-square&logo=qt&logoColor=white)
![License](https://img.shields.io/badge/license-GPL--3.0-blue?style=flat-square)

**Publisher:** ToshiroSky &nbsp;•&nbsp; **Licensed under GPL-3.0**

</div>

---

## ✨ Features

| | |
|---|---|
| 🎯 **Precise clicking** | Set an exact interval down to the millisecond, at a fixed position or wherever your cursor is |
| 🖱️ **Any button, any click** | Left / Right / Middle click, single or double click |
| 🔁 **Flexible repeat modes** | Click until stopped, or for an exact repeat count |
| ⌨️ **Global hotkey** | Start/stop from anywhere with a customizable hotkey (`F6` by default) |
| ⏺️ **Record & Playback** | Record real mouse moves, clicks, scrolls, and key presses, then replay them once, N times, or on a loop |
| 💾 **Save/load macros** | Export recordings as `.json` macro files and reload them anytime |
| 🖥️ **Multi-monitor aware** | Fixed click positions are validated against your current monitor layout |
| 📌 **System tray support** | Minimize to tray or taskbar — your choice, remembered |
| 🪶 **Lightweight & native** | No bloated runtime — compiles to a single trimmed-down `.exe` via Nuitka |

---

## 📁 Project Structure

```
AutoClicker/
├── main.py                      # 🚀 Entry point — python main.py
├── requirements.txt
├── app/
│   └── main_window.py           # 🪟 Main window (QWidget) + app bootstrap
├── ui/                          # 🎨 Widgets, dialogs & user-facing PyQt6 UI
│   ├── click_settings_panel.py  #    Click-parameter form
│   ├── dialogs.py                #    PickLocationHelper, HotkeyCaptureDialog, MinimizeChoiceDialog
│   ├── record_playback_dialog.py #    "Record & Playback" window
│   └── tray_controller.py        #    System tray icon/menu + minimize behavior
├── core/                        # ⚙️ Non-UI application/business logic
│   ├── click_engine.py           #    pynput-backed click loop
│   ├── record_playback_engine.py #    RecordEngine / PlaybackEngine
│   ├── hotkey_controller.py      #    Global hotkey lifecycle
│   ├── settings_controller.py    #    Bridges UI widgets ↔ config persistence
│   ├── single_instance.py        #    Win32 mutex-based single-instance guard
│   └── screen_utils.py           #    Multi-monitor coordinate validation
├── config/                      # 🗂️ Persisted app settings + on-disk paths
│   ├── config.py                  #    Load/save config.json (pydantic-validated)
│   └── app_paths.py               #    Resolves the app's writable base directory
├── utils/                       # 🧰 Small shared, cross-cutting helpers
│   ├── logging_setup.py           #    Rotating file logger
│   └── app_icon.py                #    Resolves icon/asset paths on disk
├── assets/
│   └── icons/                    # 🖼️ icon.png / icon.ico / record.png / playback.png
└── build/                       # 📦 Packaging tooling (not imported by the app)
    ├── AutoClicker.windows.build.ps1  # Nuitka --onefile build script
    ├── requirements-build.txt
    └── tools/
        └── self_sign_windows.ps1      # Optional self-signing helper for the built .exe
```

> Running the build script regenerates `build/compilation-report.xml` (a Nuitka build report) each time — it's build output, not source, so it isn't checked in here.

Each package (`app/`, `ui/`, `core/`, `config/`, `utils/`) is a plain Python package (`__init__.py`, no re-exports) — modules import directly from their sibling package:

```python
from core.click_engine import ClickEngine
from ui.dialogs import PickLocationHelper
from config.config import load_config
```

---

## 🚀 Getting Started

### Run from source

```bash
pip install -r requirements.txt
python main.py
```

### Build the `.exe` (Windows only)

```powershell
pip install -r requirements.txt -r build\requirements-build.txt
.\build\AutoClicker.windows.build.ps1
```

This produces `dist\AutoClicker.exe`. See the script's own header comment for what each Nuitka flag does and why.

---

## 🕹️ Quick Usage

1. Launch the app and set your **interval**, **mouse button**, and **click type**.
2. Choose a **repeat mode** — run until stopped, or for a fixed count.
3. Pick a **position** — current cursor, or a fixed screen location.
4. Press the **hotkey** (`F6` by default, fully customizable) to start/stop clicking from anywhere.
5. Need something more complex? Open **Record & Playback** to record a real sequence of moves/clicks/keys and replay it — save it as a `.json` macro to reuse later.

---

## 📝 Notes on this layout

This is a reorganized version of the original flat-file project (all modules used to sit directly at the project root). The reorganization only moved files and updated import paths — no application logic was changed. If you're diffing against the original: `auto_clicker_app.py` became `app/main_window.py`, and its `if __name__ == "__main__":` block moved out into the new top-level `main.py`.

---

## 📜 License

This project is licensed under the **GNU General Public License v3.0 (or later)**.
That means you're free to use, study, modify, and redistribute it — including
commercially — as long as any distributed version (modified or not) stays
licensed under GPL-3.0 and comes with its source code. See [LICENSE](LICENSE)
for the full text.

---

<div align="center">

Made with 🖱️ and ☕ by **ToshiroSky**

</div>
