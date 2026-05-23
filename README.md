# TamaClaude

A Windows desktop pet that lives on your screen and mirrors your Claude Code usage habits.

A pixel-art orange creature walks back and forth across the bottom of your screen. Click it to open a panel showing its needs and your recent Claude API usage.

---

**สัตว์เลี้ยง desktop สำหรับ Windows** ที่สะท้อนพฤติกรรมการใช้ Claude Code

ตัวละคร pixel-art สีส้มเดินไปมาที่ขอบล่างหน้าจอ คลิกเพื่อเปิด panel ดูสถานะและสรุปการใช้งาน Claude API

![TamaClaude panel with State and Usage tabs]

---

## Features / ฟีเจอร์

**Desktop pet**
- Pixel sprite walks across the bottom of the screen
- Transparent, always-on-top window with no taskbar entry
- Drag to reposition with middle mouse button

**Pet needs — State tab / สถานะสัตว์เลี้ยง**
- Hunger, Happiness, Energy ค่อยๆ ลดลงตามเวลา
- Feed: ลด Hunger, เพิ่ม Happiness
- Play: เพิ่ม Happiness, ลด Energy, เพิ่ม Hunger
- Wake: ยกเลิก sleep mode
- State บันทึกลง `~/.tamaclaude/state.json` ระหว่าง session

**Claude usage — Usage tab / การใช้งาน Claude**
- อ่านจาก `~/.claude/projects/**/*.jsonl` โดยตรง ไม่ต้องใช้ Admin API
- แสดง messages, input/output tokens, cache reads, ค่าใช้จ่ายโดยประมาณ 7 วันล่าสุด
- รองรับ Opus, Sonnet, Haiku

**Controls / การควบคุม**
- Left-click sprite — เปิด/ปิด panel
- Middle-drag sprite — ย้ายตำแหน่ง
- Gear icon — ปิด panel
- System tray icon — Quit
- Ctrl+Q บน sprite — Quit

## Requirements

- Windows 10/11
- Python 3.10+
- Claude Code (สำหรับ usage parsing)

## Run

```bat
run.bat
```

สร้าง `.venv`, ติดตั้ง deps (`Pillow`, `pystray`), รันด้วย `pythonw` (ไม่มีหน้าต่าง console)

## Stack

- Python + tkinter (transparent Toplevel, color-key `#010203`)
- Pillow — procedural pixel-art sprites, no PNG assets
- pystray — system tray icon (optional; graceful fallback if missing)
