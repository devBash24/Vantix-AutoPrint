Vantix AutoPrint – Requirements
🧩 1. Product Overview

Vantix AutoPrint is a lightweight desktop application that allows users to:

Drag and drop documents
Automatically print them in sequence
Control printer settings and timing between prints
🎯 Target Users
Offices handling bulk documents
Admin staff
Print shops (light use)
Anyone doing repetitive printing
⚙️ 2. Core Features
🟢 2.1 Drag & Drop Printing
User can drag files into the app
Files are automatically added to a queue
Printing starts automatically (if enabled)

Supported formats:

PDF
DOC / DOCX
JPG / PNG / TIFF
🟢 2.2 Print Queue Management
Display list of queued files
Show:
File name
Status (Pending, Printing, Completed, Failed)
Actions:
Remove single file
Clear all files
Reorder (optional for MVP)
🟢 2.3 Default Printer Management
Detect available system printers
Allow user to:
Select printer
Set as default inside app
Save selection locally
🟢 2.4 Print Interval Control
User sets delay between prints
Input:
Numeric field (seconds)
Behavior:
Wait X seconds before printing next item
🟢 2.5 Start / Stop Control
Toggle:
Auto-print ON/OFF
Button:
Start Printing
Pause Printing
🟢 2.6 Manual File Add
“Add Files” button
Opens file picker
Adds to queue
🟢 2.7 Status Indicator
Show:
Ready / Printing / Paused / Error
Display:
Items in queue
Current file printing
Next print countdown

🚀 3. Release Checklist (Windows)
- Build both one-folder and portable artifacts using `build.py`.
- Validate first run on a clean Windows VM:
  - no Microsoft Word installed (Word preflight warning),
  - no printers installed (soft guard and disabled Start button),
  - regular PDF/image printing still works.
- Verify SmartScreen/AV behavior on unsigned builds.
- Code-sign executables before broad distribution to reduce SmartScreen and AV friction.
