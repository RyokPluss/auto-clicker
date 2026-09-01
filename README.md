<div align="center">
  <img src="assets/icons/icon.png" width="96" alt="Auto Clicker icon">

  # AutoClicker
  ### Precision click automation for Windows

  <p>
    <img alt="platform" src="https://img.shields.io/badge/platform-Windows-0078D6?logo=windows&logoColor=white">
    <img alt="release" src="https://img.shields.io/badge/release-v1.2.0-brightgreen">
    <img alt="build" src="https://img.shields.io/badge/build-passing-success">
    <img alt="license" src="https://img.shields.io/badge/license-Proprietary-red">
  </p>

  <img src="./assets/desgins/autoclicker-banner-2.png" alt="AutoClicker banner" width="720">
</div>

<br>

## Overview

**AutoClicker** is a lightweight Windows app for automating mouse clicks with precise timing. It has a clean, no-frills interface built for repetitive-click use cases — testing, gaming, form filling, or any workflow where clicks need to fire on a schedule instead of by hand.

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

## Release & Support Lifecycle

| Version | Series | Status | Platforms | Notes | Released | Support Ends |
|---|---|:---:|---|---|---|---|
| 1.0.0 | Short-term | ⚫ Legacy | Windows, macOS, Linux | Initial public release | 2026-08-02 | 2026-09-03 |
| 1.1.0 | Short-term | ⚫ Legacy | Windows | [Releases](../../releases) | 2026-08-21 | 2026-09-23 |
| 1.2.0 | Short-term | ✅ Current | Windows | [Releases](../../releases) | 2026-08-25 | 2026-10-14 |
| 2.0.0 | LTS | 🛠️ Planned | Windows | Will be open source | — | — |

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
