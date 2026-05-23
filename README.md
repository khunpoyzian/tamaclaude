# TamaClaude

สัตว์เลี้ยง pixel-art บน Windows ที่ใช้ชีวิตบนหน้าจอและแสดงสรุปการใช้งาน [Claude Code](https://claude.ai/code) ของคุณแบบ real-time

> A Windows desktop pet that lives on your screen and shows your Claude Code usage in real-time.

---

## มันคืออะไร / What is it?

ตัวละครสีส้มตัวเล็กเดินไปมาที่ขอบล่างหน้าจอตลอดเวลา คลิกที่ตัวละครเพื่อเปิด panel ดูสถานะและค่าใช้จ่าย Claude API 7 วันล่าสุด

A small orange creature walks along the bottom of your screen. Click it to open a panel with pet stats and your last 7 days of Claude API usage.

<!-- screenshots: add images to screenshots/ folder and uncomment
![Sprite](screenshots/sprite.png)
![Tooltip](screenshots/tooltip.png)
![Panel](screenshots/panel.png)
-->

---

## ติดตั้งและรัน / Installation

**ต้องมี:** Windows 10/11, Python 3.10+, [Claude Code](https://claude.ai/code)

```bat
git clone https://github.com/khunpoyzian/tamaclaude.git
cd tamaclaude
run.bat
```

`run.bat` จะสร้าง virtual environment, ติดตั้ง dependencies, และรันโปรแกรมโดยอัตโนมัติ (ไม่มีหน้าต่าง console)

> `run.bat` creates a virtual environment, installs dependencies, and launches the app automatically — no console window.

---

## ใช้งาน / Usage

| การกระทำ | ผล |
|---|---|
| คลิกซ้ายที่ตัวละคร | เปิด/ปิด panel |
| กด middle mouse แล้วลาก | ย้ายตำแหน่งตัวละคร |
| System tray icon | Quit |
| Ctrl+Q | Quit |

### State tab — สถานะสัตว์เลี้ยง

Hunger, Happiness, Energy ค่อยๆ ลดลงตามเวลาจริง สามารถดูแลได้ผ่าน Actions:

- **Feed** — ลด Hunger, เพิ่ม Happiness
- **Play** — เพิ่ม Happiness, ลด Energy
- **Sleep** — เข้าสู่ sleep mode (Energy ฟื้นตัวเร็วขึ้น)

สถานะบันทึกอัตโนมัติลง `C:\Users\{ชื่อ}\.tamaclaude\state.json`

### Usage tab — สรุปการใช้งาน Claude

อ่านข้อมูลจาก Claude Code logs บนเครื่องโดยตรง ไม่ต้องใช้ API key พิเศษ แสดง:

- จำนวน messages
- Input / Output tokens
- Cache read tokens
- ค่าใช้จ่ายโดยประมาณ (USD) — รองรับ Opus, Sonnet, Haiku

---

## Stack (สำหรับนักพัฒนา)

- **Python + tkinter** — transparent always-on-top window
- **Pillow** — สร้าง pixel-art sprite แบบ procedural (ไม่มีไฟล์รูปภาพ)
- **pystray** — system tray icon (optional)
