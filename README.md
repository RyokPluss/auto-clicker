<div align="center">
  <img src="assets/icons/icon.png" width="88" alt="AutoClicker icon" style="border-radius: 20px;">

  <h1>AutoClicker</h1>
  <p><b>Precision click automation for Windows — set it, forget it, let it click.</b></p>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows-blue">
  <img alt="release" src="https://img.shields.io/badge/release-v2.0.0-green">
  <img alt="license" src="https://img.shields.io/badge/license-GPL--3.0-blue">
</p>

  <br>

  <img src="./assets/desgins/autoclicker-banner-2.png" alt="AutoClicker banner" width="760" style="border-radius: 14px; box-shadow: 0 8px 24px rgba(0,0,0,0.18);">
</div>

<br>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-at-a-glance">At a Glance</a> •
  <a href="#-security-notice">Security Notice</a> •
  <a href="#-getting-started">Getting Started</a> •
  <a href="#-supported-platforms--versions">Platforms</a> •
  <a href="#-whats-new-in-v200">Changelog</a> •
  <a href="#-feedback--issues">Feedback</a>
</p>

<br>

## 📌 Overview

**AutoClicker** is a lightweight Windows app for automating mouse clicks with precise, reliable timing. It has a clean, no-frills interface built for repetitive-click workflows — testing, gaming, form filling, or anything where clicks need to fire on a schedule instead of by hand.

It ships ready to run, with a global hotkey to start and stop it from anywhere and a system tray presence that keeps it out of your way.

<br>

## 🔐 Security Notice

> **⚠️ Please upgrade to v2.0.0 or later.**
> Versions prior to v2.0.0 were packaged with **PyInstaller**. From **v2.0.0 onward, AutoClicker is compiled with Nuitka**, which produces a genuinely compiled binary rather than a bundled interpreter + bytecode archive. In practice this means:
> - **Fewer false-positive AV flags** — PyInstaller's bundling pattern is commonly (and often incorrectly) flagged by antivirus engines; Nuitka's compiled output is far less prone to this.
> - **Harder to tamper with or unpack** — there's no easily extractable `.pyc`/bytecode payload sitting inside the executable.
> - **Faster startup and lower overhead**, since there's no interpreter bootstrap step.
> - **Signed, verified releases** going forward (see [At a Glance](#-at-a-glance)).
>
> If you're running a v1.x build, grab the latest release from the [Releases](../../releases) page — older PyInstaller builds are no longer maintained and should be considered legacy/unsupported.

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
| 🔒 **Hardened security & privacy** | Compiled with Nuitka (v2.0.0+) for stronger tamper resistance and fewer AV false positives |
| 🧪 **Reliability tested** | Core click logic and settings behavior covered by an internal test suite |

<br>

## 📊 At a Glance

| Metric | Detail |
|---|---|
| 🪶 Lightweight | ~28 MB — no background services beyond the app itself |
| ⚡ Sub-millisecond accuracy | Precision timing keeps click intervals tight, even at high frequency |
| 🚀 2x faster response | Doubled click and input response speed over v1.0.0 |
| 🔋 Near-zero resource usage | Minimal CPU and memory footprint, even during long sessions |
| 🔐 Signed & verified releases | Every release is signed to protect against tampering |
| 🛡️ Compiled build (v2.0+) | Built with Nuitka instead of PyInstaller — recommended over legacy builds |

<div align="center">
  <br>
  <img src="./assets/desgins/autoclicker-preview.png" alt="AutoClicker screenshot" width="680" style="border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,0.15);">
</div>

<br>

## 🆕 What's New in v2.0.0

| Update | Details |
|---|---|
| 🛡️ **Nuitka compilation** | Rebuilt from PyInstaller to Nuitka — a real compiled executable, more resistant to tampering and far less likely to trip antivirus heuristics |
| ⚡ **Faster Record & Playback** | Fixed the slowness issue — record & playback now runs smoothly and with full precision |
| 🛠️ **Core Fixes** | Resolved bugs in the core files that were occasionally causing random slowdowns and crashes |
| 🏗️ **Infrastructure Overhaul** | Improved and restructured the app's underlying infrastructure |
| 📦 **Smaller Footprint** | App size reduced from 34MB to 28MB — same great features, better performance |
| 🔓 **Now Open Source** | The app's source code is now open source, so anyone can view and modify its files |

> **📣 Roadmap note**
> The current interface and configuration stay stable through the **v2.x** series. Starting with **v3.0**, AutoClicker moves to a redesigned experience with integrated AI features.

<br>

<div align="center">
  <img src="./assets/desgins/autoclicker-table.png" alt="AutoClicker version support table" width="680" style="border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,0.15);">
</div>

<p align="center"><sub><b>Status legend:</b> ✅ Current &nbsp;·&nbsp; ⚫ Legacy (critical fixes only) &nbsp;·&nbsp; 🟡 End of Support &nbsp;·&nbsp; 🔴 End of Life</sub></p>

<p align="center"><sub><b>Build note:</b> v2.0.0 and later are built with <b>Nuitka</b>. Versions before v2.0.0 were built with <b>PyInstaller</b> and are no longer recommended — please upgrade.</sub></p>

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

Grab the **latest release (v2.0.0 or later)** from the [Releases](../../releases) page and run the Windows installer/executable. No additional setup, runtimes, or dependencies are required — just download and launch.

> **Note:** Auto-updates have been removed — check the Releases page periodically for new versions. If you're currently on a v1.x (PyInstaller-built) release, upgrading is strongly recommended — see the [Security Notice](#-security-notice) above.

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
  <img alt="Nuitka" src="https://img.shields.io/badge/Nuitka-fed700?style=flat-square&logoColor=black">
</p>

- [Python](https://www.python.org/)
- [PyQt6](https://pypi.org/project/PyQt6/)
- [Nuitka](https://nuitka.net/) — used from v2.0.0 onward in place of PyInstaller

<br>

## 💬 Feedback & Issues

Found a bug or have a feature request? Please [open an issue](../../issues) describing what happened, your OS, and the app version.

<br>

## 📄 License

This project is licensed under the **GNU General Public License v3.0**.
That means you're free to use, study, modify, and redistribute it — including
commercially — as long as any distributed version (modified or not) stays
licensed under GPL-3.0 and comes with its source code. See [LICENSE](LICENSE)
for the full text.

> ⚠️ **Warning**
> Auto-clicking may violate the terms of service of some games, applications, or platforms. Use responsibly and at your own risk.

<br>

<div align="center">
  <sub>Made with 🖱️ for people who click a lot.</sub>
</div>
