<p align="center">
  <img src="assets/icons/icon.png" width="96" alt="Auto Clicker icon">
</p>

<h1 align="center">Auto Clicker</h1>

<p align="center">
  A lightweight, high-performance auto-clicking utility for Windows.
</p>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows-blue">
  <img alt="release" src="https://img.shields.io/badge/release-v1.1.0-blue">
  <img alt="build" src="https://img.shields.io/badge/build-passing-brightgreen">
  <img alt="license" src="https://img.shields.io/badge/license-Proprietary-red">
</p>

---

## Overview

**Auto Clicker** is a small desktop app for automating mouse clicks with precise timing. It runs natively on Windows, with a clean, simple interface for repetitive-click use cases — testing, gaming, form filling, or any workflow where clicks need to fire on a schedule instead of by hand.

It ships as a ready-to-run app, with a global hotkey to start and stop it from anywhere and a system tray presence so it stays out of your way.

## Features

- 🖱️ **Configurable click loop** — set interval (hours/minutes/seconds/milliseconds), mouse button (left/right/middle), and single or double click
- 🔁 **Flexible repeat modes** — click a fixed number of times or run until stopped
- 🎯 **Fixed or current position clicking** — click wherever the cursor is, or lock to a screen coordinate you pick visually
- ⌨️ **Global hotkey toggle** — start/stop clicking from any window with a customizable hotkey (default `F6`)
- 🧰 **System tray support** — minimize to tray or taskbar, with your preference remembered
- ⚙️ **Persistent settings** — all click parameters and preferences are saved between sessions
- 🪶 **Lightweight & fast** — ~34 MB install, near-zero CPU/memory at idle, sub-millisecond click timing
- 🧪 **Reliability tested** — core click logic and settings behavior are covered by an internal test suite

## At a Glance

| | |
|---|---|
| 🪶 **~34 MB install** | No background services beyond the app itself |
| 🔐 **Signed & verified releases** | Every release is signed to protect against tampering |

![Auto Clicker screenshot](Screenshot%202026-08-20%20232134.png)

## What's New in v1.1.0

- 🐛 Fixed random crashes and cases where the app would appear to freeze
- 🎨 Refined the UI/UX for a smoother overall experience
- 📦 Reduced install size from 39 MB to 34 MB, with further reductions planned
- ⚡ Doubled click speed and input response time, and significantly lowered CPU/memory usage
- 💻 **Windows-only going forward** — macOS and Linux support has been dropped
- 🚫 Removed the auto-update system — see [Release & Support Lifecycle](#release--support-lifecycle) for how updates are now announced

## Release & Support Lifecycle

| Version | Status | Platforms | Released | Support Ends | Release Notes |
|---------|--------|-----------|----------|---------------|----------------|
| 1.0.0 | ⚫ Legacy | Windows, macOS, Linux | 2026-08-02 | 2026-09-03 | Initial public release |
| 1.1.0 | ✅ Current | Windows | 2026-08-21 | 2026-09-23 | [View changelog](../../releases/tag/v1.1.0) |
| 1.2.0 | 📝 Planned | Windows | — | — | — |

**Legend:** ✅ Current — actively supported · ⚫ Legacy — critical fixes only · 🟡 End of Support — no longer patched · 🔴 End of Life — deprecated, do not use

> Auto-updates were removed as of v1.1.0. If a release ships with a serious issue, an advisory will be posted on the [Releases](../../releases) page.

## Supported Platforms & Versions

| Platform | Minimum Version | Architecture | Status | Notes |
|----------|------------------|---------------|--------|-------|
| Windows | Windows 10 (1809+) | x64 | ✅ Fully supported | Older builds may work but are untested |
| macOS | — | — | ❌ Discontinued (v1.1.0+) | Last supported in v1.0.0 |
| Linux | — | — | ❌ Discontinued (v1.1.0+) | Last supported in v1.0.0 |

> Running into issues on an unlisted Windows version? Open an issue with your OS build and app version.

## Getting Started

### Download

Grab the latest release from the [Releases](../../releases) page and run the Windows installer.

No additional setup, runtimes, or dependencies required — download and launch.

Auto-updates have been removed as of v1.1.0, so check the Releases page periodically for new versions.

### Usage

1. Launch the app.
2. Set your interval, mouse button, click type, and repeat mode.
3. Choose **current position**, or pick a **fixed position** on screen.
4. Press **Start** (or your hotkey — default `F6`) to begin clicking, and press it again to stop.
5. Minimize to the tray or taskbar to keep it running in the background.

## Built With

- [Python](https://www.python.org/)
- [PyQt6](https://pypi.org/project/PyQt6/)

## Feedback & Issues

Found a bug or have a feature request? [Open an issue](../../issues) with what happened, your OS, and the app version.

## License

This project is proprietary software — see [LICENSE](LICENSE) for full terms.

**In short:** you may download and use the app, but you may not modify it, claim ownership of it, or redistribute it as your own without prior written permission from the publisher.

## Disclaimer

Auto-clicking may violate the terms of service of some games, apps, or platforms. Use at your own risk.
