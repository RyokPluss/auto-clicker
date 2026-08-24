<p align="center">
  <img src="assets/icons/icon.png" width="96" alt="Auto Clicker Logo">
</p>

<h1 align="center">Auto Clicker</h1>

<p align="center">
  <strong>A lightweight, high-performance auto-clicking utility built natively for Windows.</strong>
</p>

<p align="center">
  <a href="#supported-platforms--versions"><img alt="Platform" src="https://img.shields.io/badge/Platform-Windows-0078D4?style=for-the-badge&logo=windows&logoColor=white"></a>
  <a href="#release--support-lifecycle"><img alt="Version" src="https://img.shields.io/badge/Release-v1.1.0-blue?style=for-the-badge"></a>
  <a href="#"><img alt="Build Status" src="https://img.shields.io/badge/Build-Passing-brightgreen?style=for-the-badge"></a>
  <a href="#license"><img alt="License" src="https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge"></a>
</p>

---

## Overview

**Auto Clicker** is a streamlined desktop application engineered for high-precision mouse automation. Optimized exclusively for Windows, it features a minimalist interface designed to handle repetitive clicking workloads—whether for software testing, gaming automation, form filling, or high-frequency scheduling.

Ships as a portable, standalone application featuring global hotkey interception and system tray integration to stay completely out of your workflow.

---

## Features

- 🖱️ **Granular Control** — Configure click intervals down to milliseconds, select mouse buttons (Left, Right, Middle), and toggle single or double-click modes.
- 🔁 **Flexible Repeat Options** — Execute a precise click counter or run continuously until manually stopped.
- 🎯 **Targeting Modes** — Click dynamically at your active cursor location or freeze coordinates to a fixed screen location.
- ⌨️ **Global Hotkey Support** — Instant start/stop toggle from any window using customizable hotkeys (Default: `F6`).
- 🧰 **System Tray Native** — Minimize cleanly to the Windows system tray or taskbar with persistent state memory.
- ⚙️ **Persistent Configurations** — Automatically preserves your preferences and click intervals across sessions.
- 🪶 **Minimal Resource Footprint** — Optimized to consume near-zero CPU and RAM while actively running.
- ⚡ **Enhanced Engine Speed** — Optimized event loops deliver tighter, sub-millisecond response timing over previous versions.

---

## Performance At a Glance

| Feature | Metric / Details |
| :--- | :--- |
| **Executable Size** | ~34 MB (Standalone — no background dependencies) |
| **Precision Timing** | Sub-millisecond accuracy for high-frequency automation |
| **Engine Speed** | 2x lower input latency compared to v1.0.0 |
| **System Overhead** | Near-zero CPU & Memory utilization at idle and during execution |
| **Security** | Digitally signed releases for integrity verification |

---

## Screenshots

<p align="center">
  <img src="Screenshot%202026-08-20%20232134.png" alt="Auto Clicker Screenshot" width="700">
</p>

---

## What's New in v1.1.0

> [!NOTE]
> **Auto-update system removed:** Starting with v1.1.0, automatic update checks have been deprecated. Please monitor the [Releases](../../releases) page for future updates.

- 🛠️ **Stability Fixes:** Resolved sporadic application hangs and thread deadlocks.
- 🎨 **UI Refresh:** Cleaned up control layouts and visual padding.
- 💻 **Platform Focus:** Specialized exclusively for Windows (macOS & Linux support deprecated).
- 📦 **Binary Reduction:** Reduced overall package footprint from 39 MB down to 34 MB.
- ⚡ **Engine Optimizations:** Doubled click throughput and input polling response times.

---

## Release & Support Lifecycle

| Version | Series | Status | Supported Platforms | Notes | Release Date | End of Support |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1.0.0** | Short-Term | ⚫ Legacy | Windows, macOS, Linux | Initial public release | 2026-08-02 | 2026-09-03 |
| **1.1.0** | Short-Term | ✅ Current | Windows | Latest stable build | 2026-08-21 | 2026-09-23 |
| **1.2.0** | Short-Term | 📝 Planned | Windows | Planned maintenance update | — | — |

**Status Legend:**  
✅ **Current** (Active support) • ⚫ **Legacy** (Critical security patches only) • 🟡 **End of Support** • 🔴 **End of Life**

---

## Supported Platforms

| Platform | Minimum Requirement | Architecture | Status |
| :--- | :--- | :--- | :--- |
| **Windows** | Windows 10 (Build 1809+) | x64 | ✅ Fully Supported |
| **macOS / Linux** | — | — | ❌ Deprecated as of v1.1.0 |
| **Mobile / Tablet** | — | — | ❌ Not Supported |

---

## Quick Start Guide

### 1. Installation

1. Download the latest release executable from the [Releases](../../releases) section.
2. Launch the `.exe` file directly. No setup wizard or external software runtime is required.

### 2. Basic Operation

1. **Configure Parameters:** Set your target interval (Hours / Minutes / Seconds / Milliseconds) and click type.
2. **Select Position:** Choose **Current Cursor** or click **Pick Location** to lock specific screen coordinates.
3. **Execute:** Press **`F6`** (or click **Start**) to initiate clicking. Press **`F6`** again to halt.
4. **Minimize:** Send the application to the System Tray to maintain background operation.

---

## Tech Stack

* **Language:** [Python 3.11+](https://www.python.org/)
* **GUI Framework:** [PyQt6](https://pypi.org/project/PyQt6/)

---

## Issues & Support

If you encounter bugs, unexpected behavior, or platform-specific edge cases:
1. Navigate to the [Issues](../../issues) tab.
2. Provide a brief description of the issue along with your exact Windows build version.

---

## License & Legal Disclaimer

### License
This application is released under a **Proprietary License**. You are permitted to download and use this application for personal or commercial purposes. You may **not** reverse engineer, modify, redistribute, or re-license this software without express written permission from the maintainers.

### Disclaimer
> [!WARNING]
> Automated clicking tools may violate the Terms of Service (ToS) of certain third-party games, online services, or enterprise platforms. Use this application responsibly and at your own discretion.
