# TamaClaude

A Windows desktop pet that lives on your screen and mirrors your Claude Code usage habits.

A pixel-art orange creature walks back and forth across the bottom of your screen. Click it to open a panel showing its needs and your recent Claude API usage.

![TamaClaude panel with State and Usage tabs]

## Features

**Desktop pet**
- Pixel sprite walks across the bottom of the screen
- Transparent, always-on-top window with no taskbar entry
- Drag to reposition with middle mouse button

**Pet needs (State tab)**
- Hunger, Happiness, Energy — decay passively over time
- Feed: reduces hunger, boosts happiness
- Play: boosts happiness, drains energy and increases hunger
- Wake: cancels sleep mode
- State persists to `~/.tamaclaude/state.json` between runs

**Claude usage (Usage tab)**
- Reads `~/.claude/projects/**/*.jsonl` — no Admin API needed
- Shows messages, input/output tokens, cache reads, and estimated cost for the last 7 days
- Pricing table covers Opus, Sonnet, and Haiku models

**Controls**
- Left-click sprite — toggle panel
- Middle-drag sprite — reposition
- Gear icon in panel — close panel
- System tray icon — Quit
- Ctrl+Q on sprite — Quit

## Requirements

- Windows 10/11
- Python 3.10+
- Claude Code installed (for usage parsing)

## Run

```bat
run.bat
```

Creates a `.venv`, installs deps (`Pillow`, `pystray`), and launches with `pythonw` (no console window).

## Stack

- Python + tkinter (transparent Toplevel, color-key `#010203`)
- Pillow — procedural pixel-art sprites, no PNG assets
- pystray — system tray icon (optional; graceful fallback if missing)
