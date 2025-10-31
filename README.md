# 🗺️ หาเส้นทางอัจฉริยะ (Intelligent Path Finder)

โปรแกรมหาเส้นทางอัจฉริยะที่ใช้ Dijkstra's Algorithm เพื่อหาเส้นทางที่สั้นที่สุดหรือประหยัดพลังงานที่สุด พัฒนาด้วย Python และ PyQt6 พร้อม UI ที่ทันสมัยและใช้งานง่าย

## ✨ คุณสมบัติหลัก

### 🎯 การค้นหาเส้นทาง

- 🔍 ค้นหาเส้นทางที่สั้นที่สุด (ระยะทาง)
- ⚡ ค้นหาเส้นทางที่ประหยัดพลังงานที่สุด
- 🗺️ แสดงแผนที่เครือข่ายเส้นทางแบบ Interactive
- 📊 แสดงผลลัพธ์แบบละเอียด (ระยะทาง, พลังงาน, จำนวนจุดที่ผ่าน)

### 🎨 ส่วนติดต่อผู้ใช้

- 🌙 Dark Mode / ☀️ Light Mode (กด Ctrl+D)
- 📱 Sidebar Navigation แบบหมวดหมู่
- 🎯 แผนที่แสดงเส้นทางแบบ Visual พร้อมไฮไลท์
- 📋 ตารางแสดงข้อมูลเส้นทางทั้งหมด
- 🔍 ค้นหาข้อมูลในตารางแบบ Real-time

### 📁 การจัดการข้อมูล

- ➕ เพิ่มเส้นทางใหม่
- ❌ ลบเส้นทางที่มีอยู่
- � บันทึก/โหลดข้อมูล (JSON)
- � Export ข้อมูล (PDF, PNG, CSV, Text)
- � Import ข้อมูล (JSON, CSV, Excel)
- 🔄 ล้างข้อมูลทั้งหมด

### 📊 การวิเคราะห์และรายงาน

- 📈 กราฟเปรียบเทียบระยะทาง vs พลังงาน
- 📜 ประวัติการค้นหา (10 รายการล่าสุด)
- 📂 ไฟล์ที่เปิดล่าสุด
- 📖 คู่มือการใช้งาน Dijkstra's Algorithm แบบละเอียด

## โครงสร้างโปรเจกต์

```
mini_project1/
├── main.py              # UI หลักของโปรแกรม (PyQt6)
├── graph.py             # คลาส Graph และ Dijkstra's Algorithm
├── requirements.txt     # dependencies
└── README.md           # เอกสารนี้
```

## 📁 โครงสร้างโปรเจกต์

```
intelligent-path-finder/
├── main.py              # Entry point หลัก
├── requirements.txt     # Python dependencies
├── README.md           # เอกสารนี้
├── .gitignore          # Git ignore rules
│
├── core/               # โมดูลหลัก
│   └── graph.py       # Graph class + Dijkstra's Algorithm
│
├── ui/                 # ส่วนติดต่อผู้ใช้
│   ├── main_window.py # หน้าต่างหลัก
│   ├── dialogs.py     # Dialog classes
│   └── styles.py      # Dark/Light Mode styles
│
└── utils/              # ฟังก์ชันช่วยเหลือ
    ├── export.py      # Export functions
    └── import_data.py # Import functions
```

## 🚀 การติดตั้ง

### ข้อกำหนดระบบ

- Python 3.8 ขึ้นไป
- Linux / macOS / Windows

### ติดตั้งแบบ System Packages (แนะนำสำหรับ Linux)

```bash
# ติดตั้ง PyQt6 และ dependencies
sudo apt update
sudo apt install python3-pyqt6 python3-matplotlib python3-networkx

# ติดตั้งฟอนต์ภาษาไทย
sudo apt install fonts-thai-tlwg

# รันโปรแกรม
python3 main.py
```

### ติดตั้งแบบ Virtual Environment

```bash
# Clone repository (ถ้ามี)
git clone <repository-url>
cd intelligent-path-finder

# สร้าง virtual environment
python3 -m venv venv

# เปิดใช้งาน virtual environment
source venv/bin/activate  # Linux/macOS
# หรือ
venv\Scripts\activate     # Windows

# ติดตั้ง dependencies
pip install -r requirements.txt

# รันโปรแกรม
python main.py
```

## 📖 วิธีใช้งาน

### การค้นหาเส้นทาง

1. เลือกจุดเริ่มต้นจาก dropdown
2. เลือกจุดหมายปลายทางจาก dropdown
3. เลือกโหมดการเพิ่มประสิทธิภาพ:
   - 🚗 เส้นทางที่สั้นที่สุด (ระยะทาง)
   - ⚡ เส้นทางที่ประหยัดพลังงานที่สุด
4. กดปุ่ม "🔍 ค้นหาเส้นทางที่ดีที่สุด"
5. ดูผลลัพธ์ที่แสดงเส้นทาง ระยะทาง และพลังงานที่ใช้
6. แผนที่จะแสดงเส้นทางที่เลือกพร้อมไฮไลท์

### การจัดการข้อมูล

- **เพิ่มเส้นทาง**: คลิก "➕ เพิ่มเส้นทางใหม่" ใน Sidebar
- **ลบเส้นทาง**: คลิก "❌ ลบเส้นทาง" และเลือกเส้นทางที่ต้องการลบ
- **บันทึก**: คลิก "💾 บันทึก" เพื่อบันทึกเป็นไฟล์ JSON
- **โหลด**: คลิก "📂 โหลด" เพื่อโหลดไฟล์ JSON (ลบข้อมูลเดิมทั้งหมด)
- **ล้างข้อมูล**: คลิก "🗑️ ล้างข้อมูลทั้งหมด" (ระวัง: ไม่สามารถกู้คืนได้)

### การ Export/Import

**Export** (ส่งออกข้อมูล):

- PDF - รายงานแบบเต็ม
- PNG - รูปภาพแผนที่
- CSV - ข้อมูลเส้นทาง
- Text - รายงานข้อความ

**Import** (นำเข้าข้อมูล - เพิ่มเข้าไปในข้อมูลเดิม):

- JSON - รองรับ 2 รูปแบบ (routes/edges)
- CSV - ไฟล์ข้อมูลเส้นทาง
- Excel - ไฟล์ .xlsx

**ความแตกต่าง**:

- 📂 **โหลด (JSON)**: ลบข้อมูลเดิม → โหลดใหม่ทั้งหมด
- 📥 **Import (JSON/CSV/Excel)**: เก็บข้อมูลเดิม → เพิ่มข้อมูลใหม่เข้าไป

### Keyboard Shortcuts

- `Ctrl+D` - สลับ Dark/Light Mode
- `F1` - เปิดคู่มือการใช้งาน

## ข้อมูลเส้นทางตัวอย่าง

โปรแกรมมีข้อมูลเส้นทางระหว่างเมืองต่างๆ ในภาคกลางและภาคตะวันออก:

- กรุงเทพ ↔ ชลบุรี, นครปฐม, สมุทรปราการ
- ชลบุรี ↔ ระยอง
- นครปฐม ↔ ราชบุรี, สมุทรสาคร
- และอื่นๆ

## อัลกอริทึมที่ใช้

**Dijkstra's Algorithm** - อัลกอริทึมสำหรับหาเส้นทางที่สั้นที่สุดในกราฟ โดยใช้ Priority Queue (heap) เพื่อเลือกจุดที่มีต้นทุนต่ำที่สุดในแต่ละรอบ

## 🛠️ เทคโนโลยีที่ใช้

- **Python 3.8+** - ภาษาหลัก
- **PyQt6** - GUI Framework
- **Matplotlib** - สร้างกราฟและแผนที่
- **NetworkX** - จัดการและแสดงผล Graph
- **ReportLab** - สร้างไฟล์ PDF
- **Pandas** - จัดการข้อมูล Excel/CSV
- **heapq** - Priority Queue สำหรับ Dijkstra's Algorithm

## 🏗️ สถาปัตยกรรม

โปรเจกต์ใช้สถาปัตยกรรมแบบ Modular Design:

- **core/** - Business Logic และ Algorithm
- **ui/** - User Interface และ Presentation
- **utils/** - Helper Functions และ Utilities

ข้อดี:

- แยกส่วนชัดเจน ง่ายต่อการบำรุงรักษา
- Test แต่ละโมดูลได้อิสระ
- Reusable - นำโค้ดไปใช้ที่อื่นได้
- Scalable - ขยายฟีเจอร์ได้ง่าย

## หมวดหมู่และฟังก์ชันหลัก

### 1. การจัดการกราฟ (graph.py)

**Graph Class**

- `add_node(node)` - เพิ่มจุด (node) ในกราฟ
- `add_edge(from_node, to_node, distance, energy)` - เพิ่มเส้นทางระหว่างสองจุด พร้อมระยะทางและพลังงาน
- `dijkstra(start, end, optimize)` - หาเส้นทางที่ดีที่สุดด้วย Dijkstra's Algorithm
  - ใช้ Priority Queue (heapq) เพื่อเลือกจุดที่มีต้นทุนต่ำที่สุด
  - รองรับการเพิ่มประสิทธิภาพแบบระยะทางหรือพลังงาน
  - คืนค่า: เส้นทาง, ระยะทางรวม, พลังงานรวม
- `get_all_nodes()` - ดึงรายการจุดทั้งหมดในกราฟ
- `get_edges_from(node)` - ดึงเส้นทางทั้งหมดจากจุดที่กำหนด

### 2. ส่วนติดต่อผู้ใช้ (main.py)

**MainWindow Class**

- `init_sample_graph()` - สร้างข้อมูลเส้นทางตัวอย่าง
- `find_path()` - ค้นหาและแสดงผลเส้นทางที่ดีที่สุด
- `add_new_edge()` - เปิด dialog สำหรับเพิ่มเส้นทางใหม่
- `update_graph_table()` - อัพเดทตารางแสดงข้อมูลเส้นทาง
- `update_combo_boxes()` - อัพเดทรายการจุดใน dropdown

**AddEdgeDialog Class**

- Dialog สำหรับกรอกข้อมูลเส้นทางใหม่
- `get_data()` - ตรวจสอบและดึงข้อมูลที่ผู้ใช้กรอก

### 3. การทำงานของ Dijkstra's Algorithm

1. เริ่มจากจุดเริ่มต้น ใส่ใน Priority Queue ด้วยต้นทุน 0
2. วนลูปจนกว่า Queue จะว่าง:
   - ดึงจุดที่มีต้นทุนต่ำที่สุดออกมา
   - ถ้าเป็นจุดหมาย ให้คืนค่าเส้นทาง
   - ถ้าไม่ใช่ ให้ตรวจสอบจุดข้างเคียงทั้งหมด
   - คำนวณต้นทุนใหม่และใส่เข้า Queue
3. ใช้ visited set เพื่อป้องกันการตรวจสอบจุดซ้ำ

**Time Complexity:** O((V + E) log V) โดยที่ V = จำนวนจุด, E = จำนวนเส้นทาง

## 🎨 ภาพหน้าจอ

### Light Mode

- แสดงแผนที่เครือข่ายเส้นทาง
- ตารางข้อมูลเส้นทางทั้งหมด
- ผลลัพธ์การค้นหาแบบละเอียด

### Dark Mode

- ธีมสีเข้มสบายตา
- เหมาะสำหรับการใช้งานในที่มืด
- สลับได้ง่ายด้วย Ctrl+D

## � ไฟลแ์ตัวอย่าง

โปรเจกต์มีไฟล์ตัวอย่างให้ทดสอบ:

### sample_routes.csv

ไฟล์ CSV สำหรับ Import (16 เส้นทาง)

```bash
# ใช้งาน: Import → Import CSV → เลือก sample_routes.csv
```

### sample_routes.json

ไฟล์ JSON สำหรับ Import/โหลด (16 เส้นทาง)

```bash
# Import: Import → Import JSON → เลือก sample_routes.json
# โหลด: โหลด → เลือก sample_routes.json
```

### SAMPLE_DATA.md

คู่มือการใช้งานไฟล์ตัวอย่าง พร้อมตัวอย่างการค้นหา

## 🐛 การแก้ไขปัญหา

### ฟอนต์ภาษาไทยไม่แสดง

```bash
# ติดตั้งฟอนต์ภาษาไทย
sudo apt install fonts-thai-tlwg
```

### Import Error: PyQt6

```bash
# ใช้ system packages แทน
sudo apt install python3-pyqt6
```

### Matplotlib ไม่แสดงกราฟ

```bash
# ติดตั้ง backend
sudo apt install python3-matplotlib
```

### Import Excel ไม่ทำงาน

```bash
# ติดตั้ง openpyxl
pip install openpyxl
```

## 🔧 การพัฒนา

### Git Workflow

```bash
# Clone repository
git clone <repository-url>
cd intelligent-path-finder

# สร้าง branch ใหม่
git checkout -b feature/new-feature

# Commit changes
git add .
git commit -m "Add new feature"

# Push to remote
git push origin feature/new-feature
```

### Code Style

- ใช้ Python PEP 8 style guide
- Docstrings สำหรับทุก function/class
- Type hints (ถ้าเป็นไปได้)
- Comments เป็นภาษาไทยหรืออังกฤษ

## 📌 หมายเหตุ

- โครงสร้างใช้ relative imports (`from ui.main_window import MainWindow`)
- ต้องรันจากไดเรกทอรีหลัก (`intelligent-path-finder/`)
- ไฟล์ที่ export จะถูก ignore โดย .gitignore
- Virtual environment (`venv/`) ไม่ถูก commit

## 📝 License

MIT License - ใช้งานได้อย่างอิสระ

## 🤝 การมีส่วนร่วม

ยินดีรับ Pull Requests และ Issues ทุกประเภท!

## ผู้พัฒนา

👨‍💻 **ชื่อ:** Jack_iT  
📧 **อีเมล:** Sitthidet.SR@gmail.com  
🔗 **GitHub:** [github.com/Sitthidet-SR](https://github.com/Sitthidet-SR)

---

© 2025 Jack_iT. All Rights Reserved.
