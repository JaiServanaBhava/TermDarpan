<div align="center">

# TermDarpan

### *Your webcam, mirrored in smooth 24-bit colored ASCII letters — right inside the terminal.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](#installation)
[![Color](https://img.shields.io/badge/ANSI-24--bit%20Truecolor-FF6B35?style=for-the-badge)](#features)
[![Privacy](https://img.shields.io/badge/100%25%20Offline-Zero%20Cloud-2EA043?style=for-the-badge)](#why-termdarpan-is-unique)

<br/>

[Overview](#overview) •
[Why TermDarpan is Unique](#why-termdarpan-is-unique) •
[What's New](#whats-new) •
[Installation](#installation) •
[Controls](#controls) •
[License](#license)

</div>

---

## Overview

**TermDarpan** (*Darpan* = mirror in Hindi) is a lightweight, offline-first Python utility that captures your live webcam feed and renders it directly inside your terminal using **pure colored ASCII characters** — no block-graphics shortcuts, no browser, and no external server.

Built and tuned specifically for **Windows**, it replaces macOS-only window APIs and broken OpenCV GUI calls with native Win32 console handling and smooth, flicker-free in-place terminal rendering.

---

## Why TermDarpan is Unique

Most terminal webcam scripts are either macOS/Linux-only, render flickering black-and-white noise, or rely on block characters (`▀`/`█`) to fake resolution. **TermDarpan** takes a different approach:

* **Pure Colored ASCII Letters Only** — Renders genuine text characters (` .:-=+*#%@`) in 24-bit TrueColor ANSI (with a 256-color fallback), keeping the authentic ASCII aesthetic while staying readable.
* **Built for Windows First** — Replaces macOS `Quartz` calls with native `ctypes` Win32 APIs, enables `ENABLE_VIRTUAL_TERMINAL_PROCESSING` automatically, and reads keyboard controls via `msvcrt` without relying on OpenCV `highgui`.
* **No Twitching or Shimmer** — Uses Exponential Moving Average (EMA) temporal smoothing combined with a pixel deadband so sensor grain and auto-exposure fluctuations don't cause jittery frames.
* **Clearer Facial Features** — Applies CLAHE local contrast enhancement, Gaussian denoising, and Sobel edge emphasis before mapping pixels to characters so eyes, brows, and contours stay sharp.
* **100% Offline & Local** — Every frame stays in memory on your machine. No cloud APIs, no telemetry, no uploads.

---

## What's New

* **TrueColor & 256-Color ANSI Engine** — Live toggle between 24-bit RGB and 256-color terminal palettes.
* **Steady Video-Like Pacing** — Locked to a smooth **15 FPS** target loop with low-latency `CAP_PROP_BUFFERSIZE = 1` capture.
* **Flicker-Free In-Place Rendering** — Overwrites the terminal buffer cleanly using ANSI cursor homing (`\x1b[H`) instead of scrolling line-by-line.
* **Mirrored Feed by Default** — Horizontally flips the camera so movement feels natural like a real mirror.
* **Safe Bounds Clamping** — Eliminates empty-slice `cvtColor` crashes when running in full-frame or terminal-crop modes.
* **Interactive Hotkeys** — Instant `q`, `c`, and `f` controls right from the console.

---

## Installation

### Prerequisites
* Windows 10 or Windows 11
* **Windows Terminal** recommended for crisp 24-bit TrueColor rendering
* Python 3.10+ and a working webcam

### 1. Clone the repository
```bash
git clone [https://github.com/YOUR-USERNAME/TermDarpan.git](https://github.com/YOUR-USERNAME/TermDarpan.git)
cd TermDarpan