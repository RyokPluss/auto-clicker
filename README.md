<div align="center">
  <img src="assets/icons/icon.png" width="88" alt="AutoClicker icon" style="border-radius: 20px;">

  <h1>AutoClicker</h1>
  <p><b>Precision click automation for Windows — set it, forget it, let it click.</b></p>

  <p>
    <img alt="platform" src="https://img.shields.io/badge/platform-Windows-0078D6?style=for-the-badge&logo=windows11&logoColor=white">
    <img alt="release" src="https://img.shields.io/badge/release-v1.2.0-6C63FF?style=for-the-badge">
    <img alt="build" src="https://img.shields.io/badge/build-passing-2EA043?style=for-the-badge&logo=githubactions&logoColor=white">
    <img alt="license" src="https://img.shields.io/badge/license-Proprietary-E5484D?style=for-the-badge">
  </p>

  <br>

  <img src="./assets/desgins/autoclicker-banner-2.png" alt="AutoClicker banner" width="760" style="border-radius: 14px; box-shadow: 0 8px 24px rgba(0,0,0,0.18);">
</div>

<br>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-at-a-glance">At a Glance</a> •
  <a href="#-getting-started">Getting Started</a> •
  <a href="#-supported-platforms--versions">Platforms</a> •
  <a href="#-whats-new-in-v120">Changelog</a> •
  <a href="#-feedback--issues">Feedback</a>
</p>

<br>

## 📌 Overview

**AutoClicker** is a lightweight Windows app for automating mouse clicks with precise, reliable timing. It has a clean, no-frills interface built for repetitive-click workflows — testing, gaming, form filling, or anything where clicks need to fire on a schedule instead of by hand.

It ships ready to run, with a global hotkey to start and stop it from anywhere and a system tray presence that keeps it out of your way.

<br>

## ✨ Features

| | |
|---|---|
| 🖱️ **Configurable click loop** | Set interval (h / min / sec / ms), mouse button (left / right / middle), and single or double click |
| 🔁 **Flexible repeat modes** | Click a fixed number of times, or run until stopped |
| 🎯 **Fixed or current position** | Click wherever the cursor is, or lock to a screen coordinate you pick visually |
| ⌨️ **Global hotkey toggle** | Start/stop from any window with a customizable hotkey (default `F6`) |
| 🧰 **System tray support** | Minimize to tray or taskbar — your preference is remembered |
| ⚙️ **Persistent settings** | All click parameters and preferences are saved between sessions |
| 🎬 **Record & Playback** | Record a sequence of actions and replay it with precise accuracy |
| 🪶 **Ultra-light footprint** | Near-zero CPU and memory usage while running |
| ⚡ **Faster click response** | Tighter, more responsive click execution than earlier versions |
| 🔒 **Hardened security & privacy** | Strengthened protocols for better data protection |
| 🧪 **Reliability tested** | Core click logic and settings behavior covered by an internal test suite |

<br>

## 📊 At a Glance

| Metric | Detail |
|---|---|
| 🪶 Lightweight | ~34 MB — no background services beyond the app itself |
| ⚡ Sub-millisecond accuracy | Precision timing keeps click intervals tight, even at high frequency |
| 🚀 2x faster response | Doubled click and input response speed over v1.0.0 |
| 🔋 Near-zero resource usage | Minimal CPU and memory footprint, even during long sessions |
| 🔐 Signed & verified releases | Every release is signed to protect against tampering |

<div align="center">
  <br>
  <img src="./assets/screenshots/Screenshot%202026-08-25%20185957.png" alt="AutoClicker screenshot" width="680" style="border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,0.15);">
</div>

<br>

## 🆕 What's New in v1.2.0

| Update | Details |
|---|---|
| 🎨 Refreshed UI | A cleaner, more intuitive interface for a smoother experience |
| 🐛 Stability improvements | Resolved known bugs and improved overall performance |
| 🔒 Security & privacy | Strengthened security protocols and refined privacy controls |
| 🎬 Record & Playback | Now officially available — record actions and replay them precisely |
| ✨ General improvements | Various refinements and polish across the app |

> **📣 Roadmap note**
> The current interface and configuration stay stable through the **v2.x** series. Starting with **v3.0**, AutoClicker moves to a redesigned experience with integrated AI features.

<br>

<div align="center">
  <img src="./assets/desgins/autoclicker-table.png" alt="AutoClicker version support table" width="680" style="border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,0.15);">
</div>

<p align="center"><sub><b>Status legend:</b> ✅ Current &nbsp;·&nbsp; ⚫ Legacy (critical fixes only) &nbsp;·&nbsp; 🟡 End of Support &nbsp;·&nbsp; 🔴 End of Life</sub></p>

<br>

## 💻 Supported Platforms & Versions

| Platform | Minimum Version | Architecture | Status |
|---|---|:---:|:---:|
| 🪟 Windows | Windows 10 (1809+) | x64 | ✅ Fully supported |
| 📱 Phones | — | — | — |
| 📲 Tablet | — | — | — |

> Older Windows versions may still work but are untested and unsupported. If you run into issues on an unlisted version, please open an issue with your OS details.

<br>

## 🚀 Getting Started

### Download

Grab the latest release from the [Releases](../../releases) page and run the Windows installer/executable. No additional setup, runtimes, or dependencies are required — just download and launch.

> **Note:** Auto-updates have been removed — check the Releases page periodically for new versions.

### Usage

1. **Launch** the app.
2. **Configure** your desired interval, mouse button, click type, and repeat mode.
3. **Choose a target** — current cursor position, or a fixed position you pick visually on screen.
4. **Start clicking** — press **Start** (or your hotkey, default `F6`) to begin, and press it again to stop.
5. **Record & Playback** — capture a sequence of actions and replay it on demand.
6. **Run in the background** — minimize to the tray or taskbar to keep it out of your way.

<br>

## 🛠️ Built With

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="PyQt6" src="https://img.shields.io/badge/PyQt6-41CD52?style=flat-square&logo=qt&logoColor=white">
</p>

- [Python](https://www.python.org/)
- [PyQt6](https://pypi.org/project/PyQt6/)

<br>

## 💬 Feedback & Issues

Found a bug or have a feature request? Please [open an issue](../../issues) describing what happened, your OS, and the app version.

<br>

## 📄 License

This project is proprietary software — see the [LICENSE](LICENSE) file for full terms.

**In short:** you may download and use the app, but you may **not** modify it, claim ownership of it, or redistribute it as your own without prior written permission from the publisher.

> ⚠️ **Warning**
> Auto-clicking may violate the terms of service of some games, applications, or platforms. Use responsibly and at your own risk.

<br>

<div align="center">
  <sub>Made with 🖱️ for people who click a lot.</sub>
</div>
It ships ready to run, with a global hotkey to start and stop it from anywhere and a system tray presence that keeps it out of your way.

<br>

## Features

| | |
|---|---|
| 🖱️ **Configurable click loop** | Set interval (h / min / sec / ms), mouse button (left / right / middle), and single or double click |
| 🔁 **Flexible repeat modes** | Click a fixed number of times, or run until stopped |
| 🎯 **Fixed or current position** | Click wherever the cursor is, or lock to a screen coordinate you pick visually |
| ⌨️ **Global hotkey toggle** | Start/stop from any window with a customizable hotkey (default `F6`) |
| 🧰 **System tray support** | Minimize to tray or taskbar — your preference is remembered |
| ⚙️ **Persistent settings** | All click parameters and preferences are saved between sessions |
| 🎬 **Record & Playback** | Record a sequence of actions and replay it with precise accuracy |
| 🪶 **Ultra-light footprint** | Near-zero CPU and memory usage while running |
| ⚡ **Faster click response** | Tighter, more responsive click execution than earlier versions |
| 🔒 **Hardened security & privacy** | Strengthened protocols for better data protection |
| 🧪 **Reliability tested** | Core click logic and settings behavior covered by an internal test suite |

<br>

## At a Glance

| Metric | Detail |
|---|---|
| 🪶 Lightweight | ~34 MB — no background services beyond the app itself |
| ⚡ Sub-millisecond accuracy | Precision timing keeps click intervals tight, even at high frequency |
| 🚀 2x faster response | Doubled click and input response speed over v1.0.0 |
| 🔋 Near-zero resource usage | Minimal CPU and memory footprint, even during long sessions |
| 🔐 Signed & verified releases | Every release is signed to protect against tampering |

<div align="center">
  <img src="./assets/screenshots/Screenshot%202026-08-25%20185957.png" alt="AutoClicker screenshot" width="640">
</div>

<br>

## What's New in v1.2.0

| Update | Details |
|---|---|
| 🎨 Refreshed UI | A cleaner, more intuitive interface for a smoother experience |
| 🐛 Stability improvements | Resolved known bugs and improved overall performance |
| 🔒 Security & privacy | Strengthened security protocols and refined privacy controls |
| 🎬 Record & Playback | Now officially available — record actions and replay them precisely |
| ✨ General improvements | Various refinements and polish across the app |

> **Note**
> The current interface and configuration stay stable through the **v2.x** series. Starting with **v3.0**, AutoClicker moves to a redesigned experience with integrated AI features.

<br>

<div align="center">
  <img src="./assets/desgins/autoclicker-table.png" alt="AutoClicker screenshot" width="640">
</div>

**Status legend:** ✅ Current · ⚫ Legacy (critical fixes only) · 🟡 End of Support · 🔴 End of Life

<br>

## Supported Platforms & Versions

| Platform | Minimum Version | Architecture | Status |
|---|---|:---:|:---:|
| Windows | Windows 10 (1809+) | x64 | ✅ Fully supported |
| Phones | — | — | — |
| Tablet | — | — | — |

> Older Windows versions may still work but are untested and unsupported. If you run into issues on an unlisted version, please open an issue with your OS details.

<br>

## Getting Started

### Download

Grab the latest release from the [Releases](../../releases) page and run the Windows installer/executable. No additional setup, runtimes, or dependencies are required — just download and launch.

> Auto-updates have been removed — check the Releases page periodically for new versions.

### Usage

1. Launch the app.
2. Set your desired interval, mouse button, click type, and repeat mode.
3. Choose **current position** or pick a **fixed position** on screen.
4. Press **Start** (or your hotkey — default `F6`) to begin clicking, and press it again to stop.
5. Use **Record & Playback** to capture a sequence of actions and replay it on demand.
6. Minimize to the tray or taskbar to keep it running in the background.

<br>

## Built With

- [Python](https://www.python.org/)
- [PyQt6](https://pypi.org/project/PyQt6/)

<br>

## Feedback & Issues

Found a bug or have a feature request? Please [open an issue](../../issues) describing what happened, your OS, and the app version.

<br>

## License

This project is proprietary software — see the [LICENSE](LICENSE) file for full terms.

**In short:** you may download and use the app, but you may **not** modify it, claim ownership of it, or redistribute it as your own without prior written permission from the publisher.

> **Warning**
> Auto-clicking may violate the terms of service of some games, applications, or platforms. Use responsibly and at your own risk.
