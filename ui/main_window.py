"""
Main Window Module
หน้าต่างหลักของแอพพลิเคชัน
"""

import json
import csv
from datetime import datetime
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QPushButton, QLabel, QComboBox, QTextEdit, QGroupBox, 
                              QRadioButton, QButtonGroup, QTableWidget, QTableWidgetItem,
                              QLineEdit, QMessageBox, QFileDialog, QHeaderView, 
                              QMenu, QScrollArea, QDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QAction, QKeySequence

# Import จากโมดูลที่แยกแล้ว
from core.graph import Graph
from ui.styles import AppStyles
from ui.dialogs import AddEdgeDialog, RemoveEdgeDialog
from utils.export import DataExporter
from utils.import_data import DataImporter

# Matplotlib
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import networkx as nx
import numpy as np

# ค้นหาและตั้งค่าฟอนต์ภาษาไทย
thai_fonts = []
for font in fm.fontManager.ttflist:
    if 'Garuda' in font.name or 'Waree' in font.name or 'Loma' in font.name:
        thai_fonts.append(font.name)

if thai_fonts:
    plt.rcParams['font.family'] = thai_fonts[0]
else:
    # ใช้ฟอนต์ default ถ้าไม่เจอฟอนต์ไทย
    plt.rcParams['font.family'] = 'sans-serif'

plt.rcParams['axes.unicode_minus'] = False


# AddEdgeDialog ถูกย้ายไปที่ ui/dialogs.py แล้ว
# import จาก ui.dialogs แทน


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🗺️ หาเส้นทางอัจฉริยะ - Intelligent Path Finder")
        
        # กำหนดขนาดหน้าต่างที่เหมาะสม
        self.setGeometry(100, 50, 1400, 850)  # x, y, width, height
        
        # ตั้งค่าขนาดขั้นต่ำ
        self.setMinimumSize(1000, 600)
        
        # ตัวแปรสำหรับ Dark Mode
        self.dark_mode = False
        
        # ประวัติการค้นหา (เก็บ 10 รายการล่าสุด)
        self.search_history = []
        
        # Recent Files (เก็บ 5 ไฟล์ล่าสุด)
        self.recent_files = []
        self.load_recent_files()
        
        # ตั้งค่า Keyboard Shortcuts
        self.setup_shortcuts()
        
        # ตั้งค่าสไตล์ของแอพพลิเคชัน
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #ddd;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #333;
            }
            QComboBox {
                padding: 5px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: white;
            }
            QComboBox:hover {
                border: 1px solid #4CAF50;
            }
            QRadioButton {
                padding: 5px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
                color: white;
            }
            QHeaderView::section {
                background-color: #f0f0f0;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #4CAF50;
                font-weight: bold;
            }
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: #fafafa;
                padding: 5px;
            }
        """)
        
        # สร้างกราฟตัวอย่าง
        self.graph = Graph()
        self.init_sample_graph()
        
        # สร้าง central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # สร้าง main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # หัวข้อและแบนเนอร์
        header_widget = QWidget()
        header_widget.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4CAF50, stop:1 #45a049); border-radius: 10px; padding: 15px;")
        header_layout = QVBoxLayout()
        header_widget.setLayout(header_layout)
        
        title = QLabel("🗺️ หาเส้นทางอัจฉริยะ")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Intelligent Path Finder with Dijkstra's Algorithm")
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #e8f5e9; background: transparent;")
        header_layout.addWidget(subtitle)
        
        main_layout.addWidget(header_widget)
        
        # สร้าง layout แนวนอนสำหรับ sidebar และเนื้อหา
        main_content_layout = QHBoxLayout()
        
        # ===== SIDEBAR =====
        sidebar = QWidget()
        sidebar.setMaximumWidth(250)
        sidebar.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #e8f5e9, stop:1 #c8e6c9);
                border-right: 3px solid #4CAF50;
            }
            QPushButton {
                text-align: left;
                padding: 10px 12px;
                border: none;
                border-radius: 5px;
                background-color: white;
                color: #2e7d32;
                font-size: 12px;
                margin: 2px;
                border-left: 3px solid transparent;
            }
            QPushButton:hover {
                background-color: #4CAF50;
                color: white;
                border-left: 3px solid #2e7d32;
            }
            QPushButton:pressed {
                background-color: #388e3c;
                color: white;
            }
            QLabel {
                color: #1b5e20;
                font-weight: bold;
                padding: 8px 12px;
                font-size: 10px;
                background-color: transparent;
                margin-top: 5px;
            }
        """)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(2)  # ลดระยะห่างระหว่างปุ่ม
        sidebar_layout.setContentsMargins(5, 5, 5, 5)  # ลด margin
        sidebar.setLayout(sidebar_layout)
        
        # สร้าง scroll area สำหรับ sidebar
        from PyQt6.QtWidgets import QScrollArea
        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidget(sidebar)
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setMaximumWidth(250)
        sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sidebar_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)  # ซ่อนแถบเลื่อน
        sidebar_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        # Logo/Title
        logo_label = QLabel("🗺️ ROUTE\nANALYZER")
        logo_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                stop:0 #4CAF50, stop:1 #45a049);
            padding: 12px;
            color: white;
            border-radius: 8px;
            margin: 3px;
            border: 2px solid #2e7d32;
        """)
        sidebar_layout.addWidget(logo_label)
        
        # หมวดหมู่: การค้นหา
        sidebar_layout.addWidget(QLabel("🔍 SEARCH"))
        
        search_btn = QPushButton("  ค้นหาเส้นทาง")
        search_btn.clicked.connect(self.find_path)
        sidebar_layout.addWidget(search_btn)
        
        alt_routes_btn = QPushButton("  เส้นทางทางเลือก")
        alt_routes_btn.clicked.connect(self.find_alternative_routes)
        sidebar_layout.addWidget(alt_routes_btn)
        
        history_btn = QPushButton("  ประวัติการค้นหา")
        history_btn.clicked.connect(self.show_search_history)
        sidebar_layout.addWidget(history_btn)
        
        # หมวดหมู่: จัดการข้อมูล
        sidebar_layout.addWidget(QLabel("📊 DATA"))
        
        clear_btn = QPushButton("  ล้างข้อมูลทั้งหมด")
        clear_btn.clicked.connect(self.clear_all_data)
        sidebar_layout.addWidget(clear_btn)
        
        # หมวดหมู่: ไฟล์
        sidebar_layout.addWidget(QLabel("💾 FILE"))
        
        save_btn = QPushButton("  บันทึก (Ctrl+S)")
        save_btn.clicked.connect(self.save_graph)
        sidebar_layout.addWidget(save_btn)
        
        load_btn = QPushButton("  โหลด (Ctrl+O)")
        load_btn.clicked.connect(self.load_graph)
        sidebar_layout.addWidget(load_btn)
        
        recent_btn = QPushButton("  ไฟล์ล่าสุด")
        recent_btn.clicked.connect(self.show_recent_files)
        sidebar_layout.addWidget(recent_btn)
        
        # หมวดหมู่: Import/Export
        sidebar_layout.addWidget(QLabel("📤 EXPORT"))
        
        self.export_button = QPushButton("  Export")
        self.export_button.clicked.connect(self.show_export_menu)
        sidebar_layout.addWidget(self.export_button)
        
        self.import_button = QPushButton("  Import")
        self.import_button.clicked.connect(self.show_import_menu)
        sidebar_layout.addWidget(self.import_button)
        
        # หมวดหมู่: การวิเคราะห์
        sidebar_layout.addWidget(QLabel("📈 ANALYSIS"))
        
        stats_btn = QPushButton("  สถิติ")
        stats_btn.clicked.connect(self.show_statistics)
        sidebar_layout.addWidget(stats_btn)
        
        compare_btn = QPushButton("  กราฟเปรียบเทียบ")
        compare_btn.clicked.connect(self.show_comparison_chart)
        sidebar_layout.addWidget(compare_btn)
        
        # หมวดหมู่: ตั้งค่า
        sidebar_layout.addWidget(QLabel("⚙️ SETTINGS"))
        
        self.dark_btn = QPushButton("🌙 Dark Mode (Ctrl+D)")
        self.dark_btn.clicked.connect(self.toggle_dark_mode)
        sidebar_layout.addWidget(self.dark_btn)
        
        help_btn = QPushButton("  คู่มือ (F1)")
        help_btn.clicked.connect(self.show_algorithm_info)
        sidebar_layout.addWidget(help_btn)
        
        sidebar_layout.addStretch()
        
        # Footer ใน sidebar
        footer_label = QLabel("© 2025 Jack_iT")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_label.setStyleSheet("""
            color: #558b2f;
            font-size: 10px;
            padding: 10px;
            background-color: transparent;
            border-top: 1px solid #a5d6a7;
        """)
        sidebar_layout.addWidget(footer_label)
        
        # เพิ่ม sidebar scroll area เข้า main layout
        main_content_layout.addWidget(sidebar_scroll)
        
        # ===== CONTENT AREA =====
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_widget.setLayout(content_layout)
        
        # ส่วนบน: ควบคุมและตั้งค่า
        control_panel = QWidget()
        control_panel.setMinimumHeight(450)  # ตั้งความสูงเท่ากับแผนที่
        left_layout = QVBoxLayout()
        control_panel.setLayout(left_layout)
        
        # กลุ่มเลือกจุดเริ่มต้นและปลายทาง
        selection_group = QGroupBox("เลือกจุดเริ่มต้นและปลายทาง")
        selection_layout = QHBoxLayout()
        selection_group.setLayout(selection_layout)
        
        # จุดเริ่มต้น
        start_layout = QVBoxLayout()
        start_label = QLabel("จุดเริ่มต้น:")
        self.start_combo = QComboBox()
        self.start_combo.setEditable(True)  # ให้พิมพ์ค้นหาได้
        self.start_combo.addItems(self.graph.get_all_nodes())
        start_layout.addWidget(start_label)
        start_layout.addWidget(self.start_combo)
        selection_layout.addLayout(start_layout)
        
        # จุดหมายปลายทาง
        end_layout = QVBoxLayout()
        end_label = QLabel("จุดหมายปลายทาง:")
        self.end_combo = QComboBox()
        self.end_combo.setEditable(True)  # ให้พิมพ์ค้นหาได้
        self.end_combo.addItems(self.graph.get_all_nodes())
        if len(self.graph.get_all_nodes()) > 1:
            self.end_combo.setCurrentIndex(1)
        end_layout.addWidget(end_label)
        end_layout.addWidget(self.end_combo)
        selection_layout.addLayout(end_layout)
        
        left_layout.addWidget(selection_group)
        
        # กลุ่มเลือกโหมดการเพิ่มประสิทธิภาพ
        optimize_group = QGroupBox("โหมดการเพิ่มประสิทธิภาพ")
        optimize_layout = QVBoxLayout()
        optimize_group.setLayout(optimize_layout)
        
        self.optimize_group = QButtonGroup()
        self.distance_radio = QRadioButton("เส้นทางที่สั้นที่สุด (ระยะทาง)")
        self.energy_radio = QRadioButton("เส้นทางที่ประหยัดพลังงานที่สุด")
        self.distance_radio.setChecked(True)
        
        self.optimize_group.addButton(self.distance_radio)
        self.optimize_group.addButton(self.energy_radio)
        
        optimize_layout.addWidget(self.distance_radio)
        optimize_layout.addWidget(self.energy_radio)
        
        left_layout.addWidget(optimize_group)
        
        # ปุ่มหลักๆ เท่านั้น
        button_style = """
            QPushButton {
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                color: white;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                opacity: 0.9;
            }
            QPushButton:pressed {
                padding-top: 14px;
                padding-bottom: 10px;
            }
        """
        
        # ปุ่มค้นหา
        self.search_button = QPushButton("🔍 ค้นหาเส้นทางที่ดีที่สุด")
        self.search_button.setStyleSheet(button_style + "QPushButton { background-color: #4CAF50; } QPushButton:hover { background-color: #45a049; }")
        self.search_button.clicked.connect(self.find_path)
        left_layout.addWidget(self.search_button)
        
        # ปุ่มจัดการเส้นทาง
        manage_layout = QHBoxLayout()
        
        self.add_edge_button = QPushButton("➕ เพิ่ม")
        self.add_edge_button.setStyleSheet(button_style + "QPushButton { background-color: #2196F3; font-size: 13px; padding: 10px; } QPushButton:hover { background-color: #0b7dda; }")
        self.add_edge_button.clicked.connect(self.add_new_edge)
        manage_layout.addWidget(self.add_edge_button)
        
        self.edit_button = QPushButton("✏️ แก้ไข")
        self.edit_button.setStyleSheet(button_style + "QPushButton { background-color: #FFC107; color: black; font-size: 13px; padding: 10px; } QPushButton:hover { background-color: #FFB300; }")
        self.edit_button.clicked.connect(self.edit_edge)
        manage_layout.addWidget(self.edit_button)
        
        self.delete_button = QPushButton("🗑️ ลบ")
        self.delete_button.setStyleSheet(button_style + "QPushButton { background-color: #F44336; font-size: 13px; padding: 10px; } QPushButton:hover { background-color: #D32F2F; }")
        self.delete_button.clicked.connect(self.delete_edge)
        manage_layout.addWidget(self.delete_button)
        
        left_layout.addLayout(manage_layout)
        left_layout.addStretch()  # เพิ่มพื้นที่ว่างด้านล่าง
        
        # ส่วนขวา: แสดงแผนภาพกราฟ
        graph_visual_group = QGroupBox("แผนภาพเครือข่ายเส้นทาง")
        graph_visual_layout = QVBoxLayout()
        graph_visual_group.setLayout(graph_visual_layout)
        
        self.figure = Figure(figsize=(8, 7))  # กว้าง 8, สูง 7
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(450)  # ความสูงขั้นต่ำพอดี
        graph_visual_layout.addWidget(self.canvas)
        
        # จัด layout ส่วนบน
        top_layout = QHBoxLayout()
        top_layout.addWidget(control_panel, 1)
        top_layout.addWidget(graph_visual_group, 2)
        
        content_layout.addLayout(top_layout, 3)  # ส่วนบนได้พื้นที่ 3 ส่วน
        
        # ส่วนล่าง: แสดงผลลัพธ์และตาราง
        bottom_layout = QHBoxLayout()
        
        # ผลลัพธ์
        result_group = QGroupBox("ผลลัพธ์")
        result_layout = QVBoxLayout()
        result_group.setLayout(result_layout)
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setFont(QFont("Courier", 10))
        self.result_text.setMinimumHeight(200)  # ลดความสูงขั้นต่ำ
        result_layout.addWidget(self.result_text)
        
        # ตารางแสดงข้อมูลเส้นทางทั้งหมด
        graph_table_group = QGroupBox("ข้อมูลเส้นทางทั้งหมดในระบบ")
        graph_table_layout = QVBoxLayout()
        graph_table_group.setLayout(graph_table_layout)
        
        # เพิ่มช่องค้นหา
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍 ค้นหา:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("พิมพ์ชื่อจุดเพื่อค้นหา...")
        self.search_input.textChanged.connect(self.filter_table)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        graph_table_layout.addLayout(search_layout)
        
        self.graph_table = QTableWidget()
        self.graph_table.setColumnCount(4)
        self.graph_table.setHorizontalHeaderLabels(["จาก", "ไปยัง", "ระยะทาง (กม.)", "พลังงาน (หน่วย)"])
        self.graph_table.setMinimumHeight(200)  # ลดความสูงขั้นต่ำ
        
        # ปิด scrollbar ของตาราง
        self.graph_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graph_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # ให้คอลัมน์ขยายตามพื้นที่ที่เหลือ
        header = self.graph_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        self.update_graph_table()
        graph_table_layout.addWidget(self.graph_table)
        
        bottom_layout.addWidget(result_group, 2)  # ผลลัพธ์ซ้าย 2 ส่วน
        bottom_layout.addWidget(graph_table_group, 2)  # ตารางขวา 2 ส่วน
        
        content_layout.addLayout(bottom_layout, 2)  # ส่วนล่างได้พื้นที่ 2 ส่วน
        
        # เพิ่ม Footer ด้านล่าง
        footer_widget = QWidget()
        footer_layout = QHBoxLayout()
        footer_widget.setLayout(footer_layout)
        
        self.footer_info = QLabel("© 2025 Jack_iT | Email: Sitthidet.SR@gmail.com | GitHub: github.com/Sitthidet-SR")
        self.footer_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer_info.setStyleSheet("""
            QLabel {
                padding: 8px;
                font-size: 10px;
                color: #666;
                background-color: transparent;
            }
        """)
        footer_layout.addWidget(self.footer_info)
        content_layout.addWidget(footer_widget)
        
        # เพิ่ม scroll area สำหรับ content
        content_scroll = QScrollArea()
        content_scroll.setWidget(content_widget)
        content_scroll.setWidgetResizable(True)
        content_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        
        # เพิ่ม content scroll เข้า main layout
        main_content_layout.addWidget(content_scroll)
        
        main_layout.addLayout(main_content_layout)
    
    def init_sample_graph(self):
        """สร้างกราฟตัวอย่างของเมืองต่างๆ"""
        # เพิ่มเส้นทาง (จุดเริ่ม, จุดสิ้นสุด, ระยะทาง, พลังงาน)
        self.graph.add_edge("กรุงเทพ", "ชลบุรี", 80, 50)
        self.graph.add_edge("กรุงเทพ", "นครปฐม", 50, 30)
        self.graph.add_edge("กรุงเทพ", "สมุทรปราการ", 30, 20)
        self.graph.add_edge("ชลบุรี", "ระยอง", 70, 45)
        self.graph.add_edge("ชลบุรี", "สมุทรปราการ", 60, 40)
        self.graph.add_edge("นครปฐม", "ราชบุรี", 60, 35)
        self.graph.add_edge("นครปฐม", "สมุทรสาคร", 40, 25)
        self.graph.add_edge("สมุทรปราการ", "สมุทรสาคร", 45, 28)
        self.graph.add_edge("ราชบุรี", "เพชรบุรี", 90, 60)
        self.graph.add_edge("ระยอง", "จันทบุรี", 80, 55)
    
    def update_graph_table(self):
        """อัพเดทตารางแสดงข้อมูลเส้นทาง"""
        edges = []
        visited = set()
        
        for node in self.graph.get_all_nodes():
            for neighbor, distance, energy in self.graph.get_edges_from(node):
                edge_key = tuple(sorted([node, neighbor]))
                if edge_key not in visited:
                    edges.append((node, neighbor, distance, energy))
                    visited.add(edge_key)
        
        self.graph_table.setRowCount(len(edges))
        
        for i, (from_node, to_node, distance, energy) in enumerate(edges):
            self.graph_table.setItem(i, 0, QTableWidgetItem(from_node))
            self.graph_table.setItem(i, 1, QTableWidgetItem(to_node))
            self.graph_table.setItem(i, 2, QTableWidgetItem(f"{distance:.1f}"))
            self.graph_table.setItem(i, 3, QTableWidgetItem(f"{energy:.1f}"))
        
        self.graph_table.resizeColumnsToContents()
        
        # อัพเดทกราฟภาพด้วย
        self.draw_graph()
    
    def draw_graph(self, highlight_path=None):
        """
        วาดกราฟแสดงเครือข่ายเส้นทาง
        
        Args:
            highlight_path: เส้นทางที่ต้องการไฮไลท์ (list of nodes)
        """
        self.figure.clear()
        
        # ตั้งค่าสีพื้นหลังตาม Dark Mode
        if self.dark_mode:
            self.figure.patch.set_facecolor('#2d2d2d')
            ax = self.figure.add_subplot(111, facecolor='#2d2d2d')
            text_color = '#e0e0e0'
            no_data_color = '#888888'
        else:
            self.figure.patch.set_facecolor('white')
            ax = self.figure.add_subplot(111, facecolor='white')
            text_color = 'black'
            no_data_color = 'gray'
        
        # สร้าง NetworkX graph
        G = nx.Graph()
        
        # เพิ่ม nodes และ edges
        for node in self.graph.get_all_nodes():
            G.add_node(node)
        
        edge_labels = {}
        for node in self.graph.get_all_nodes():
            for neighbor, distance, energy in self.graph.get_edges_from(node):
                if not G.has_edge(node, neighbor):
                    G.add_edge(node, neighbor, weight=distance, energy=energy)
                    edge_labels[(node, neighbor)] = f"{distance:.0f}km"
        
        # ถ้าไม่มี nodes ให้แสดงข้อความ
        if len(G.nodes()) == 0:
            ax.text(0.5, 0.5, 'No route data\nPlease add new routes', 
                   ha='center', va='center', fontsize=14, color=no_data_color,
                   transform=ax.transAxes)
            ax.axis('off')
            self.canvas.draw()
            return
        
        # กำหนด layout
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        
        # วาด nodes
        node_colors = []
        node_labels = {}
        for node in G.nodes():
            # ใช้ตัวย่อแทนชื่อเต็ม
            node_labels[node] = node
            
            if highlight_path and node in highlight_path:
                if node == highlight_path[0]:
                    node_colors.append('#4CAF50')  # สีเขียว - จุดเริ่มต้น
                elif node == highlight_path[-1]:
                    node_colors.append('#F44336')  # สีแดง - จุดหมาย
                else:
                    node_colors.append('#FFC107')  # สีเหลือง - จุดผ่าน
            else:
                node_colors.append('#2196F3')  # สีน้ำเงิน - จุดปกติ
        
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                               node_size=2000, alpha=0.9, ax=ax)
        
        # วาด edges
        if highlight_path:
            # แยก edges ที่อยู่ในเส้นทางและไม่อยู่
            highlight_edges = []
            for i in range(len(highlight_path) - 1):
                highlight_edges.append((highlight_path[i], highlight_path[i+1]))
            
            normal_edges = [edge for edge in G.edges() if edge not in highlight_edges 
                           and (edge[1], edge[0]) not in highlight_edges]
            
            # วาด edges ปกติ
            nx.draw_networkx_edges(G, pos, edgelist=normal_edges, 
                                  width=2, alpha=0.3, edge_color='gray', ax=ax)
            
            # วาด edges ที่ไฮไลท์
            nx.draw_networkx_edges(G, pos, edgelist=highlight_edges, 
                                  width=5, alpha=0.9, edge_color='#FF5722', 
                                  arrows=True, arrowsize=20, ax=ax)
        else:
            nx.draw_networkx_edges(G, pos, width=2, alpha=0.5, edge_color='gray', ax=ax)
        
        # วาด labels (ชื่อเมือง) - ใช้ฟอนต์ที่รองรับภาษาไทย
        label_bg_color = '#2d2d2d' if self.dark_mode else 'white'
        for node, (x, y) in pos.items():
            ax.text(x, y, node, fontsize=9, fontweight='bold',
                   ha='center', va='center', color=text_color,
                   fontproperties=fm.FontProperties(family='Garuda'),
                   bbox=dict(boxstyle='round,pad=0.3', facecolor=label_bg_color, 
                            edgecolor='none', alpha=0.8))
        
        # วาด edge labels (ระยะทาง)
        edge_label_pos = {}
        for edge, label in edge_labels.items():
            x = (pos[edge[0]][0] + pos[edge[1]][0]) / 2
            y = (pos[edge[0]][1] + pos[edge[1]][1]) / 2
            ax.text(x, y, label, fontsize=8, ha='center', va='center',
                   fontproperties=fm.FontProperties(family='Garuda'),
                   bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', 
                            edgecolor='orange', alpha=0.7))
        
        # สร้าง legend
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#4CAF50', 
                      markersize=10, label='Start'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#F44336', 
                      markersize=10, label='End'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#FFC107', 
                      markersize=10, label='Path'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#2196F3', 
                      markersize=10, label='Node')
        ]
        ax.legend(handles=legend_elements, loc='upper right', fontsize=8)
        
        ax.set_title("Network Route Map", fontsize=14, fontweight='bold', pad=20, color=text_color)
        ax.axis('off')
        
        self.canvas.draw()
    
    def find_path(self):
        """ค้นหาเส้นทางที่ดีที่สุดด้วย Dijkstra's Algorithm"""
        start = self.start_combo.currentText()
        end = self.end_combo.currentText()
        
        if start == end:
            self.result_text.setText("❌ จุดเริ่มต้นและจุดหมายปลายทางต้องไม่เหมือนกัน!")
            return
        
        optimize = 'distance' if self.distance_radio.isChecked() else 'energy'
        
        # ค้นหาเส้นทาง
        path, total_distance, total_energy = self.graph.dijkstra(start, end, optimize)
        
        if path is None:
            self.result_text.setText("❌ ไม่พบเส้นทางระหว่างจุดที่เลือก!")
            return
        
        # แสดงผลลัพธ์
        result = f"{'='*60}\n"
        result += f"🎯 ผลการค้นหาเส้นทาง\n"
        result += f"{'='*60}\n\n"
        result += f"📍 จุดเริ่มต้น: {start}\n"
        result += f"🏁 จุดหมายปลายทาง: {end}\n"
        result += f"⚙️  โหมด: {'เส้นทางที่สั้นที่สุด' if optimize == 'distance' else 'ประหยัดพลังงานที่สุด'}\n\n"
        result += f"{'='*60}\n"
        result += f"🛣️  เส้นทางที่แนะนำ:\n"
        result += f"{'='*60}\n\n"
        
        for i, node in enumerate(path, 1):
            if i < len(path):
                result += f"  {i}. {node} ➜\n"
            else:
                result += f"  {i}. {node}\n"
        
        result += f"\n{'='*60}\n"
        result += f"📊 สรุปผลลัพธ์\n"
        result += f"{'='*60}\n\n"
        result += f"📏 ระยะทางรวม: {total_distance:.1f} กิโลเมตร\n"
        result += f"⚡ พลังงานที่ใช้: {total_energy:.1f} หน่วย\n"
        result += f"🚩 จำนวนจุดที่ผ่าน: {len(path)} จุด\n"
        
        self.result_text.setText(result)
        
        # วาดกราฟพร้อมไฮไลท์เส้นทาง
        self.draw_graph(highlight_path=path)
        
        # เพิ่มเข้าประวัติการค้นหา
        self.add_to_search_history(start, end, optimize, total_distance, total_energy)
    
    def add_new_edge(self):
        """
        หมวดหมู่: การจัดการข้อมูลเส้นทาง
        
        ฟังก์ชัน: เปิด dialog สำหรับเพิ่มเส้นทางใหม่
        - แสดงฟอร์มกรอกข้อมูล
        - ตรวจสอบความถูกต้องของข้อมูล
        - เพิ่มเส้นทางเข้าสู่กราฟ
        - อัพเดท UI (dropdown และตาราง)
        """
        dialog = AddEdgeDialog(self)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            
            if data is None:
                QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง", 
                                   "กรุณากรอกข้อมูลให้ครบถ้วนและถูกต้อง\n"
                                   "- ระยะทางและพลังงานต้องเป็นตัวเลขที่มากกว่า 0")
                return
            
            from_node, to_node, distance, energy = data
            
            # เพิ่มเส้นทางเข้ากราฟ
            self.graph.add_edge(from_node, to_node, distance, energy)
            
            # อัพเดท dropdown
            self.update_combo_boxes()
            
            # อัพเดทตาราง
            self.update_graph_table()
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"เพิ่มเส้นทาง {from_node} ↔ {to_node} สำเร็จ!\n"
                                   f"ระยะทาง: {distance} กม.\n"
                                   f"พลังงาน: {energy} หน่วย")
    
    def update_combo_boxes(self):
        """
        หมวดหมู่: การจัดการ UI
        
        ฟังก์ชัน: อัพเดทรายการจุดใน dropdown ทั้งหมด
        - เก็บค่าที่เลือกไว้ก่อน
        - ล้างและเพิ่มรายการใหม่
        - คืนค่าที่เลือกไว้ (ถ้ายังมีอยู่)
        """
        current_start = self.start_combo.currentText()
        current_end = self.end_combo.currentText()
        
        nodes = self.graph.get_all_nodes()
        
        self.start_combo.clear()
        self.start_combo.addItems(nodes)
        
        self.end_combo.clear()
        self.end_combo.addItems(nodes)
        
        # คืนค่าที่เลือกไว้
        if current_start in nodes:
            self.start_combo.setCurrentText(current_start)
        if current_end in nodes:
            self.end_combo.setCurrentText(current_end)
    
    def save_graph(self):
        """
        บันทึกข้อมูลกราฟเป็นไฟล์ JSON
        """
        file_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกข้อมูลเส้นทาง", "", "JSON Files (*.json)"
        )
        
        if not file_path:
            return
        
        # เตรียมข้อมูลสำหรับบันทึก
        data = {
            "nodes": list(self.graph.nodes),
            "edges": []
        }
        
        visited = set()
        for node in self.graph.get_all_nodes():
            for neighbor, distance, energy in self.graph.get_edges_from(node):
                edge_key = tuple(sorted([node, neighbor]))
                if edge_key not in visited:
                    data["edges"].append({
                        "from": node,
                        "to": neighbor,
                        "distance": distance,
                        "energy": energy
                    })
                    visited.add(edge_key)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # เพิ่มเข้ารายการไฟล์ล่าสุด
            self.add_to_recent_files(file_path)
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"บันทึกข้อมูลเรียบร้อยแล้ว\n"
                                   f"ไฟล์: {file_path}\n"
                                   f"จำนวนจุด: {len(data['nodes'])}\n"
                                   f"จำนวนเส้นทาง: {len(data['edges'])}")
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถบันทึกไฟล์ได้\n{str(e)}")
    
    def load_graph(self):
        """
        โหลดข้อมูลกราฟจากไฟล์ JSON
        """
        file_path, _ = QFileDialog.getOpenFileName(
            self, "โหลดข้อมูลเส้นทาง", "", "JSON Files (*.json)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # สร้างกราฟใหม่
            self.graph = Graph()
            
            # เพิ่มเส้นทาง
            for edge in data["edges"]:
                self.graph.add_edge(
                    edge["from"],
                    edge["to"],
                    edge["distance"],
                    edge["energy"]
                )
            
            # อัพเดท UI
            self.update_combo_boxes()
            self.update_graph_table()
            
            # เพิ่มเข้ารายการไฟล์ล่าสุด
            self.add_to_recent_files(file_path)
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"โหลดข้อมูลเรียบร้อยแล้ว\n"
                                   f"ไฟล์: {file_path}\n"
                                   f"จำนวนจุด: {len(data['nodes'])}\n"
                                   f"จำนวนเส้นทาง: {len(data['edges'])}")
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถโหลดไฟล์ได้\n{str(e)}")
    
    def edit_edge(self):
        """
        แก้ไขข้อมูลเส้นทางที่เลือก
        """
        # ตรวจสอบว่ามีการเลือกแถวในตารางหรือไม่
        selected_rows = self.graph_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "ไม่ได้เลือกเส้นทาง", 
                               "กรุณาเลือกเส้นทางที่ต้องการแก้ไขจากตาราง")
            return
        
        # ดึงข้อมูลจากแถวที่เลือก
        row = self.graph_table.currentRow()
        from_node = self.graph_table.item(row, 0).text()
        to_node = self.graph_table.item(row, 1).text()
        distance = float(self.graph_table.item(row, 2).text())
        energy = float(self.graph_table.item(row, 3).text())
        
        # เปิด dialog แก้ไข
        dialog = AddEdgeDialog(self, edit_mode=True, 
                              initial_data=(from_node, to_node, distance, energy))
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            
            if data is None:
                QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง", 
                                   "กรุณากรอกข้อมูลให้ครบถ้วนและถูกต้อง")
                return
            
            _, _, new_distance, new_energy = data
            
            # ลบเส้นทางเก่า
            self.graph.remove_edge(from_node, to_node)
            
            # เพิ่มเส้นทางใหม่
            self.graph.add_edge(from_node, to_node, new_distance, new_energy)
            
            # อัพเดท UI
            self.update_graph_table()
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"แก้ไขเส้นทาง {from_node} ↔ {to_node} สำเร็จ!\n"
                                   f"ระยะทางใหม่: {new_distance} กม.\n"
                                   f"พลังงานใหม่: {new_energy} หน่วย")
    
    def delete_edge(self):
        """
        ลบเส้นทางที่เลือก
        """
        # ตรวจสอบว่ามีการเลือกแถวในตารางหรือไม่
        selected_rows = self.graph_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "ไม่ได้เลือกเส้นทาง", 
                               "กรุณาเลือกเส้นทางที่ต้องการลบจากตาราง")
            return
        
        # ดึงข้อมูลจากแถวที่เลือก
        row = self.graph_table.currentRow()
        from_node = self.graph_table.item(row, 0).text()
        to_node = self.graph_table.item(row, 1).text()
        
        # ยืนยันการลบ
        reply = QMessageBox.question(self, "ยืนยันการลบ", 
                                     f"คุณต้องการลบเส้นทาง {from_node} ↔ {to_node} ใช่หรือไม่?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # ลบเส้นทาง
            self.graph.remove_edge(from_node, to_node)
            
            # อัพเดท UI
            self.update_combo_boxes()
            self.update_graph_table()
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"ลบเส้นทาง {from_node} ↔ {to_node} สำเร็จ!")
    
    def show_export_menu(self):
        """แสดงเมนู Export"""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 2px solid #00BCD4;
                border-radius: 5px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
            }
            QMenu::item:selected {
                background-color: #00BCD4;
                color: white;
            }
        """)
        
        export_image = QAction("💾 Export กราฟเป็นรูปภาพ (PNG)", self)
        export_image.triggered.connect(self.export_graph_image)
        menu.addAction(export_image)
        
        export_report = QAction("📄 Export รายงาน (Text)", self)
        export_report.triggered.connect(self.export_report)
        menu.addAction(export_report)
        
        export_csv = QAction("📊 Export ข้อมูล (CSV)", self)
        export_csv.triggered.connect(self.export_csv)
        menu.addAction(export_csv)
        
        export_pdf = QAction("📕 Export รายงาน (PDF)", self)
        export_pdf.triggered.connect(self.export_pdf)
        menu.addAction(export_pdf)
        
        # แสดงเมนูที่ตำแหน่งปุ่ม
        menu.exec(self.export_button.mapToGlobal(self.export_button.rect().bottomLeft()))
    
    def export_graph_image(self):
        """Export กราฟเป็นรูปภาพ PNG"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกรูปภาพกราฟ", f"graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png", 
            "PNG Files (*.png)"
        )
        
        if file_path:
            try:
                self.figure.savefig(file_path, dpi=300, bbox_inches='tight', 
                                   facecolor='white', edgecolor='none')
                QMessageBox.information(self, "สำเร็จ", 
                                       f"บันทึกรูปภาพสำเร็จ!\nไฟล์: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "ข้อผิดพลาด", 
                                   f"ไม่สามารถบันทึกรูปภาพได้\n{str(e)}")
    
    def export_report(self):
        """Export รายงานเป็น Text"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกรายงาน", f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", 
            "Text Files (*.txt)"
        )
        
        if file_path:
            try:
                report = self.result_text.toPlainText()
                if not report or report == "":
                    report = "ยังไม่มีผลลัพธ์\nกรุณาค้นหาเส้นทางก่อน"
                
                # เพิ่มข้อมูลเพิ่มเติม
                full_report = f"""
{'='*70}
รายงานการวิเคราะห์เส้นทาง
หาเส้นทางอัจฉริยะ - Intelligent Path Finder
{'='*70}

วันที่: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
ผู้พัฒนา: Jack_iT
อีเมล: Sitthidet.SR@gmail.com

{'='*70}
ผลลัพธ์การค้นหา
{'='*70}

{report}

{'='*70}
ข้อมูลเส้นทางทั้งหมดในระบบ
{'='*70}

"""
                # เพิ่มข้อมูลจากตาราง
                for row in range(self.graph_table.rowCount()):
                    from_node = self.graph_table.item(row, 0).text()
                    to_node = self.graph_table.item(row, 1).text()
                    distance = self.graph_table.item(row, 2).text()
                    energy = self.graph_table.item(row, 3).text()
                    full_report += f"{from_node} ↔ {to_node}: {distance} กม., {energy} หน่วย\n"
                
                full_report += f"\n{'='*70}\n"
                full_report += "© 2025 Jack_iT. All Rights Reserved.\n"
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(full_report)
                
                QMessageBox.information(self, "สำเร็จ", 
                                       f"บันทึกรายงานสำเร็จ!\nไฟล์: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "ข้อผิดพลาด", 
                                   f"ไม่สามารถบันทึกรายงานได้\n{str(e)}")
    
    def export_csv(self):
        """Export ข้อมูลเส้นทางเป็น CSV"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกข้อมูล CSV", f"routes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", 
            "CSV Files (*.csv)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['จาก', 'ไปยัง', 'ระยะทาง (กม.)', 'พลังงาน (หน่วย)'])
                    
                    for row in range(self.graph_table.rowCount()):
                        from_node = self.graph_table.item(row, 0).text()
                        to_node = self.graph_table.item(row, 1).text()
                        distance = self.graph_table.item(row, 2).text()
                        energy = self.graph_table.item(row, 3).text()
                        writer.writerow([from_node, to_node, distance, energy])
                
                QMessageBox.information(self, "สำเร็จ", 
                                       f"บันทึก CSV สำเร็จ!\nไฟล์: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "ข้อผิดพลาด", 
                                   f"ไม่สามารถบันทึก CSV ได้\n{str(e)}")
    
    def import_csv(self):
        """Import ข้อมูลจาก CSV"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "เลือกไฟล์ CSV", "", "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                header = next(reader)  # ข้าม header
                
                count = 0
                errors = []
                
                for row_num, row in enumerate(reader, start=2):
                    if len(row) < 4:
                        errors.append(f"แถว {row_num}: ข้อมูลไม่ครบ")
                        continue
                    
                    try:
                        from_node = row[0].strip()
                        to_node = row[1].strip()
                        distance = float(row[2])
                        energy = float(row[3])
                        
                        if from_node and to_node and distance > 0 and energy > 0:
                            self.graph.add_edge(from_node, to_node, distance, energy)
                            count += 1
                        else:
                            errors.append(f"แถว {row_num}: ข้อมูลไม่ถูกต้อง")
                    except ValueError:
                        errors.append(f"แถว {row_num}: ระยะทางหรือพลังงานไม่ใช่ตัวเลข")
                
                # อัพเดท UI
                self.update_combo_boxes()
                self.update_graph_table()
                
                message = f"Import สำเร็จ {count} เส้นทาง"
                if errors:
                    message += f"\n\nข้อผิดพลาด {len(errors)} รายการ:\n" + "\n".join(errors[:5])
                    if len(errors) > 5:
                        message += f"\n... และอีก {len(errors)-5} รายการ"
                
                QMessageBox.information(self, "Import CSV", message)
                
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถอ่านไฟล์ CSV ได้\n{str(e)}")
    
    def clear_all_data(self):
        """ล้างข้อมูลทั้งหมด"""
        reply = QMessageBox.question(
            self, "ยืนยันการล้างข้อมูล", 
            "คุณต้องการล้างข้อมูลทั้งหมดใช่หรือไม่?\nการกระทำนี้ไม่สามารถย้อนกลับได้!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # สร้างกราฟใหม่
            self.graph = Graph()
            
            # อัพเดท UI
            self.update_combo_boxes()
            self.update_graph_table()
            self.result_text.clear()
            
            QMessageBox.information(self, "สำเร็จ", "ล้างข้อมูลทั้งหมดเรียบร้อยแล้ว!")
    
    def show_statistics(self):
        """แสดงสถิติและการวิเคราะห์ข้อมูล"""
        if len(self.graph.get_all_nodes()) == 0:
            QMessageBox.warning(self, "ไม่มีข้อมูล", "ยังไม่มีข้อมูลเส้นทางในระบบ")
            return
        
        # คำนวณสถิติ
        distances = []
        energies = []
        node_connections = {}
        
        for node in self.graph.get_all_nodes():
            connections = len(self.graph.get_edges_from(node))
            node_connections[node] = connections
            
            for neighbor, distance, energy in self.graph.get_edges_from(node):
                distances.append(distance)
                energies.append(energy)
        
        # หาค่าสถิติ
        total_routes = len(distances) // 2  # หาร 2 เพราะเป็น undirected graph
        avg_distance = sum(distances) / len(distances) if distances else 0
        avg_energy = sum(energies) / len(energies) if energies else 0
        max_distance = max(distances) if distances else 0
        min_distance = min(distances) if distances else 0
        max_energy = max(energies) if energies else 0
        min_energy = min(energies) if energies else 0
        
        # หาจุดที่มีการเชื่อมต่อมากที่สุด
        most_connected = max(node_connections.items(), key=lambda x: x[1]) if node_connections else ("", 0)
        
        # สร้าง dialog แสดงสถิติ
        dialog = QDialog(self)
        dialog.setWindowTitle("📊 สถิติและการวิเคราะห์ข้อมูล")
        dialog.setModal(True)
        dialog.resize(600, 500)
        
        dialog.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                padding: 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        # หัวข้อ
        title = QLabel("📊 สถิติและการวิเคราะห์ข้อมูลเส้นทาง")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("background-color: white; padding: 15px; border-radius: 8px; color: #4CAF50;")
        layout.addWidget(title)
        
        # เนื้อหาสถิติ
        stats_text = f"""
<div style='background-color: white; padding: 20px; border-radius: 8px;'>
<h3 style='color: #2196F3; border-bottom: 2px solid #2196F3; padding-bottom: 10px;'>📈 ข้อมูลทั่วไป</h3>
<table style='width: 100%; margin-top: 10px;'>
<tr><td><b>จำนวนจุดทั้งหมด:</b></td><td style='text-align: right;'>{len(self.graph.get_all_nodes())} จุด</td></tr>
<tr><td><b>จำนวนเส้นทางทั้งหมด:</b></td><td style='text-align: right;'>{total_routes} เส้นทาง</td></tr>
<tr><td><b>จุดที่มีการเชื่อมต่อมากที่สุด:</b></td><td style='text-align: right;'><span style='color: #FF5722; font-weight: bold;'>{most_connected[0]}</span> ({most_connected[1]} เส้นทาง)</td></tr>
</table>

<h3 style='color: #FF9800; border-bottom: 2px solid #FF9800; padding-bottom: 10px; margin-top: 20px;'>📏 สถิติระยะทาง</h3>
<table style='width: 100%; margin-top: 10px;'>
<tr><td><b>ระยะทางเฉลี่ย:</b></td><td style='text-align: right;'>{avg_distance:.2f} กม.</td></tr>
<tr><td><b>ระยะทางสูงสุด:</b></td><td style='text-align: right;'>{max_distance:.2f} กม.</td></tr>
<tr><td><b>ระยะทางต่ำสุด:</b></td><td style='text-align: right;'>{min_distance:.2f} กม.</td></tr>
<tr><td><b>ระยะทางรวม:</b></td><td style='text-align: right;'>{sum(distances)/2:.2f} กม.</td></tr>
</table>

<h3 style='color: #4CAF50; border-bottom: 2px solid #4CAF50; padding-bottom: 10px; margin-top: 20px;'>⚡ สถิติพลังงาน</h3>
<table style='width: 100%; margin-top: 10px;'>
<tr><td><b>พลังงานเฉลี่ย:</b></td><td style='text-align: right;'>{avg_energy:.2f} หน่วย</td></tr>
<tr><td><b>พลังงานสูงสุด:</b></td><td style='text-align: right;'>{max_energy:.2f} หน่วย</td></tr>
<tr><td><b>พลังงานต่ำสุด:</b></td><td style='text-align: right;'>{min_energy:.2f} หน่วย</td></tr>
<tr><td><b>พลังงานรวม:</b></td><td style='text-align: right;'>{sum(energies)/2:.2f} หน่วย</td></tr>
</table>

<h3 style='color: #9C27B0; border-bottom: 2px solid #9C27B0; padding-bottom: 10px; margin-top: 20px;'>🔗 การเชื่อมต่อของแต่ละจุด</h3>
<table style='width: 100%; margin-top: 10px;'>
"""
        
        # เพิ่มข้อมูลการเชื่อมต่อของแต่ละจุด
        sorted_nodes = sorted(node_connections.items(), key=lambda x: x[1], reverse=True)
        for node, connections in sorted_nodes[:10]:  # แสดงแค่ 10 อันดับแรก
            bar_width = int((connections / most_connected[1]) * 100) if most_connected[1] > 0 else 0
            stats_text += f"""
<tr>
    <td><b>{node}:</b></td>
    <td style='text-align: right;'>
        <div style='background: linear-gradient(to right, #9C27B0 {bar_width}%, #f0f0f0 {bar_width}%); 
                    padding: 5px; border-radius: 3px; text-align: center;'>
            {connections} เส้นทาง
        </div>
    </td>
</tr>
"""
        
        stats_text += """
</table>
</div>
"""
        
        text_browser = QTextEdit()
        text_browser.setReadOnly(True)
        text_browser.setHtml(stats_text)
        layout.addWidget(text_browser)
        
        # ปุ่มปิด
        close_button = QPushButton("✓ ปิดหน้าต่าง")
        close_button.clicked.connect(dialog.close)
        layout.addWidget(close_button)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def find_alternative_routes(self):
        """ค้นหาเส้นทางทางเลือก (Top 3)"""
        start = self.start_combo.currentText()
        end = self.end_combo.currentText()
        
        if start == end:
            QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง", 
                               "จุดเริ่มต้นและจุดหมายปลายทางต้องไม่เหมือนกัน!")
            return
        
        optimize = 'distance' if self.distance_radio.isChecked() else 'energy'
        
        # หาเส้นทางทั้งหมดโดยใช้ k-shortest paths
        all_paths = []
        
        try:
            # ใช้ NetworkX หาเส้นทางทางเลือก
            G = nx.Graph()
            for node in self.graph.get_all_nodes():
                for neighbor, distance, energy in self.graph.get_edges_from(node):
                    weight = distance if optimize == 'distance' else energy
                    if not G.has_edge(node, neighbor):
                        G.add_edge(node, neighbor, weight=weight, distance=distance, energy=energy)
            
            # หาเส้นทางทางเลือก (สูงสุด 5 เส้นทาง)
            paths = list(nx.shortest_simple_paths(G, start, end, weight='weight'))[:5]
            
            for path in paths:
                total_distance = 0
                total_energy = 0
                
                for i in range(len(path) - 1):
                    edge_data = G[path[i]][path[i+1]]
                    total_distance += edge_data['distance']
                    total_energy += edge_data['energy']
                
                all_paths.append((path, total_distance, total_energy))
            
        except nx.NetworkXNoPath:
            QMessageBox.warning(self, "ไม่พบเส้นทาง", 
                               "ไม่พบเส้นทางระหว่างจุดที่เลือก!")
            return
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")
            return
        
        if not all_paths:
            QMessageBox.warning(self, "ไม่พบเส้นทาง", 
                               "ไม่พบเส้นทางระหว่างจุดที่เลือก!")
            return
        
        # แสดงผลลัพธ์
        result = f"{'='*70}\n"
        result += f"🔍 เส้นทางทางเลือก (Alternative Routes)\n"
        result += f"{'='*70}\n\n"
        result += f"📍 จุดเริ่มต้น: {start}\n"
        result += f"🏁 จุดหมายปลายทาง: {end}\n"
        result += f"⚙️  โหมด: {'เส้นทางที่สั้นที่สุด' if optimize == 'distance' else 'ประหยัดพลังงานที่สุด'}\n"
        result += f"📊 พบเส้นทางทางเลือก: {len(all_paths)} เส้นทาง\n\n"
        
        for idx, (path, distance, energy) in enumerate(all_paths, 1):
            result += f"{'='*70}\n"
            result += f"🛣️  เส้นทางที่ {idx}\n"
            result += f"{'='*70}\n\n"
            
            for i, node in enumerate(path, 1):
                if i < len(path):
                    result += f"  {i}. {node} ➜\n"
                else:
                    result += f"  {i}. {node}\n"
            
            result += f"\n📏 ระยะทางรวม: {distance:.1f} กิโลเมตร\n"
            result += f"⚡ พลังงานที่ใช้: {energy:.1f} หน่วย\n"
            result += f"🚩 จำนวนจุดที่ผ่าน: {len(path)} จุด\n\n"
        
        self.result_text.setText(result)
        
        # วาดกราฟพร้อมไฮไลท์เส้นทางแรก
        self.draw_graph(highlight_path=all_paths[0][0])
    
    def setup_shortcuts(self):
        """ตั้งค่า Keyboard Shortcuts"""
        # Ctrl+S = Save
        save_shortcut = QKeySequence("Ctrl+S")
        save_action = QAction("Save", self)
        save_action.setShortcut(save_shortcut)
        save_action.triggered.connect(self.save_graph)
        self.addAction(save_action)
        
        # Ctrl+O = Open
        open_shortcut = QKeySequence("Ctrl+O")
        open_action = QAction("Open", self)
        open_action.setShortcut(open_shortcut)
        open_action.triggered.connect(self.load_graph)
        self.addAction(open_action)
        
        # Ctrl+N = New/Clear
        new_shortcut = QKeySequence("Ctrl+N")
        new_action = QAction("New", self)
        new_action.setShortcut(new_shortcut)
        new_action.triggered.connect(self.clear_all_data)
        self.addAction(new_action)
        
        # Ctrl+E = Export
        export_shortcut = QKeySequence("Ctrl+E")
        export_action = QAction("Export", self)
        export_action.setShortcut(export_shortcut)
        export_action.triggered.connect(self.show_export_menu)
        self.addAction(export_action)
        
        # Ctrl+D = Dark Mode
        dark_shortcut = QKeySequence("Ctrl+D")
        dark_action = QAction("Dark Mode", self)
        dark_action.setShortcut(dark_shortcut)
        dark_action.triggered.connect(self.toggle_dark_mode)
        self.addAction(dark_action)
        
        # F1 = Help
        help_shortcut = QKeySequence("F1")
        help_action = QAction("Help", self)
        help_action.setShortcut(help_shortcut)
        help_action.triggered.connect(self.show_algorithm_info)
        self.addAction(help_action)
    
    def toggle_dark_mode(self):
        """สลับระหว่าง Light Mode และ Dark Mode"""
        self.dark_mode = not self.dark_mode
        
        if self.dark_mode:
            # เปลี่ยนข้อความปุ่ม
            self.dark_btn.setText("☀️ Light Mode (Ctrl+D)")
            
            # ใช้ AppStyles แทน hardcode
            self.setStyleSheet(AppStyles.get_dark_mode_stylesheet())
            
            # อัพเดท Sidebar สำหรับ Dark Mode
            sidebar_scroll = self.findChild(QScrollArea)
            if sidebar_scroll:
                sidebar = sidebar_scroll.widget()
                sidebar.setStyleSheet(AppStyles.get_sidebar_dark_style())
            
            # อัพเดท Footer สำหรับ Dark Mode
            self.footer_info.setStyleSheet(AppStyles.get_footer_dark_style())
            
            # วาดกราฟใหม่ด้วย Dark Mode
            self.draw_graph()
            QMessageBox.information(self, "Dark Mode", "เปิดใช้งาน Dark Mode แล้ว\n(กด Ctrl+D เพื่อสลับกลับ)")
        else:
            # เปลี่ยนข้อความปุ่ม
            self.dark_btn.setText("🌙 Dark Mode (Ctrl+D)")
            
            # ใช้ AppStyles แทน hardcode
            self.setStyleSheet(AppStyles.get_light_mode_stylesheet())
            
            # อัพเดท Sidebar สำหรับ Light Mode
            sidebar_scroll = self.findChild(QScrollArea)
            if sidebar_scroll:
                sidebar = sidebar_scroll.widget()
                sidebar.setStyleSheet(AppStyles.get_sidebar_light_style())
            
            # อัพเดท Footer สำหรับ Light Mode
            self.footer_info.setStyleSheet(AppStyles.get_footer_light_style())
            
            # วาดกราฟใหม่ด้วย Light Mode
            self.draw_graph()
            QMessageBox.information(self, "Light Mode", "เปิดใช้งาน Light Mode แล้ว\n(กด Ctrl+D เพื่อสลับกลับ)")
    
    def show_comparison_chart(self):
        """แสดงกราฟเปรียบเทียบระยะทาง vs พลังงาน"""
        if len(self.graph.get_all_nodes()) == 0:
            QMessageBox.warning(self, "ไม่มีข้อมูล", "ยังไม่มีข้อมูลเส้นทางในระบบ")
            return
        
        # เก็บข้อมูลสำหรับกราฟ
        routes = []
        distances = []
        energies = []
        
        visited = set()
        for node in self.graph.get_all_nodes():
            for neighbor, distance, energy in self.graph.get_edges_from(node):
                edge_key = tuple(sorted([node, neighbor]))
                if edge_key not in visited:
                    routes.append(f"{node}-{neighbor}")
                    distances.append(distance)
                    energies.append(energy)
                    visited.add(edge_key)
        
        # สร้าง dialog แสดงกราฟ
        dialog = QDialog(self)
        dialog.setWindowTitle("📊 กราฟเปรียบเทียบระยะทาง vs พลังงาน")
        dialog.setModal(True)
        dialog.resize(1000, 600)
        
        # ตั้งค่า Dark Mode
        if self.dark_mode:
            dialog.setStyleSheet(AppStyles.get_dialog_dark_style())
        else:
            dialog.setStyleSheet(AppStyles.get_dialog_light_style())
        
        layout = QVBoxLayout()
        
        # สร้างกราฟ
        fig = Figure(figsize=(10, 6))
        
        # ตั้งค่าสีตาม Dark Mode
        if self.dark_mode:
            fig.patch.set_facecolor('#2d2d2d')
            text_color = '#e0e0e0'
            grid_color = '#555'
        else:
            fig.patch.set_facecolor('white')
            text_color = 'black'
            grid_color = '#ddd'
        
        canvas = FigureCanvas(fig)
        
        # Subplot 1: Bar Chart เปรียบเทียบ
        ax1 = fig.add_subplot(121, facecolor='#2d2d2d' if self.dark_mode else 'white')
        x = range(len(routes))
        width = 0.35
        
        bars1 = ax1.bar([i - width/2 for i in x], distances, width, label='Distance (km)', color='#2196F3', alpha=0.8)
        bars2 = ax1.bar([i + width/2 for i in x], energies, width, label='Energy (units)', color='#FF9800', alpha=0.8)
        
        ax1.set_xlabel('Routes', fontweight='bold', color=text_color)
        ax1.set_ylabel('Value', fontweight='bold', color=text_color)
        ax1.set_title('Distance vs Energy Comparison', fontweight='bold', fontsize=14, color=text_color)
        ax1.set_xticks(x)
        ax1.set_xticklabels(routes, rotation=45, ha='right', fontsize=8, color=text_color)
        ax1.tick_params(colors=text_color)
        ax1.legend(facecolor='#3d3d3d' if self.dark_mode else 'white', 
                   edgecolor=text_color, labelcolor=text_color)
        ax1.grid(axis='y', alpha=0.3, color=grid_color)
        
        # Subplot 2: Scatter Plot
        ax2 = fig.add_subplot(122, facecolor='#2d2d2d' if self.dark_mode else 'white')
        scatter = ax2.scatter(distances, energies, c=range(len(routes)), 
                             cmap='viridis', s=100, alpha=0.6, edgecolors='black')
        
        # เพิ่ม labels
        for i, route in enumerate(routes):
            ax2.annotate(route, (distances[i], energies[i]), 
                        fontsize=8, alpha=0.7, xytext=(5, 5), 
                        textcoords='offset points', color=text_color)
        
        ax2.set_xlabel('Distance (km)', fontweight='bold', color=text_color)
        ax2.set_ylabel('Energy (units)', fontweight='bold', color=text_color)
        ax2.set_title('Distance-Energy Relationship', fontweight='bold', fontsize=14, color=text_color)
        ax2.tick_params(colors=text_color)
        ax2.grid(True, alpha=0.3, color=grid_color)
        
        # เพิ่ม trend line
        if len(distances) > 1:
            z = np.polyfit(distances, energies, 1)
            p = np.poly1d(z)
            ax2.plot(distances, p(distances), "r--", alpha=0.8, linewidth=2, label=f'Trend: y={z[0]:.2f}x+{z[1]:.2f}')
            ax2.legend(facecolor='#3d3d3d' if self.dark_mode else 'white',
                      edgecolor=text_color, labelcolor=text_color)
        
        fig.tight_layout()
        
        layout.addWidget(canvas)
        
        # ปุ่มปิด
        close_button = QPushButton("✓ ปิดหน้าต่าง")
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        close_button.clicked.connect(dialog.close)
        layout.addWidget(close_button)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def show_algorithm_info(self):
        """
        หมวดหมู่: ข้อมูลและคู่มือ
        
        ฟังก์ชัน: อธิบายการทำงานของ Dijkstra's Algorithm อย่างละเอียด
        - อธิบายทีละขั้นตอนพร้อมตัวอย่าง
        - แสดงภาพรวมการทำงาน
        - อธิบายโครงสร้างข้อมูลและเหตุผลที่ใช้
        """
        info_text = """
╔═══════════════════════════════════════════════════════════════╗
║      อธิบายการทำงานของ Dijkstra's Algorithm อย่างละเอียด     ║
╚═══════════════════════════════════════════════════════════════╝

🎯 ภาพรวมการทำงาน:
   
   Dijkstra's Algorithm เป็นอัลกอริทึมที่ใช้หาเส้นทางที่สั้นที่สุด
   จากจุดเริ่มต้นไปยังจุดหมายปลายทางในกราฟ โดยใช้หลักการ
   "Greedy Algorithm" คือเลือกทางที่ดีที่สุดในแต่ละขั้นตอน

═══════════════════════════════════════════════════════════════

� กา้รทำงานแบบละเอียด (Step by Step):

┌─────────────────────────────────────────────────────────────┐
│ ขั้นตอนที่ 1: การเตรียมข้อมูลเริ่มต้น (Initialization)      │
└─────────────────────────────────────────────────────────────┘

   1.1 สร้าง Priority Queue (pq) เปล่า
       → ใช้ heapq ของ Python เพื่อเก็บจุดที่ต้องตรวจสอบ
       → จัดเรียงตามต้นทุน (cost) จากน้อยไปมาก
   
   1.2 สร้าง visited set เปล่า
       → เก็บจุดที่เยี่ยมชมแล้ว เพื่อไม่ให้ตรวจสอบซ้ำ
   
   1.3 ใส่จุดเริ่มต้นเข้า Priority Queue
       → รูปแบบ: (cost, node, path, total_distance, total_energy)
       → ตัวอย่าง: (0, "กรุงเทพ", ["กรุงเทพ"], 0, 0)
       → cost = 0 เพราะเริ่มต้นที่จุดนี้

   💡 ทำไมใช้ Priority Queue?
      เพราะต้องการเลือกจุดที่มีต้นทุนต่ำที่สุดเสมอ
      heapq ทำให้ดึงค่าต่ำสุดได้ใน O(log n) เวลา

┌─────────────────────────────────────────────────────────────┐
│ ขั้นตอนที่ 2: วนลูปหาเส้นทาง (Main Loop)                    │
└─────────────────────────────────────────────────────────────┘

   2.1 ตรวจสอบว่า Priority Queue ว่างหรือไม่
       → ถ้าว่าง = ไม่มีเส้นทางไปยังจุดหมาย (return None)
       → ถ้าไม่ว่าง = ดำเนินการต่อ
   
   2.2 ดึงจุดที่มีต้นทุนต่ำที่สุดออกมา (heappop)
       → ตัวอย่าง: (50, "ชลบุรี", ["กรุงเทพ","ชลบุรี"], 80, 50)
       → แยกข้อมูล: cost=50, current="ชลบุรี", path=[...], etc.
   
   2.3 ตรวจสอบว่าเคยเยี่ยมชมจุดนี้แล้วหรือไม่
       → ถ้าเคยเยี่ยมชม (current in visited) → ข้ามไป (continue)
       → ถ้ายังไม่เคย → เพิ่มเข้า visited set
   
   💡 ทำไมต้องตรวจสอบ visited?
      เพราะอาจมีหลายเส้นทางไปยังจุดเดียวกัน
      เราต้องการเส้นทางที่ดีที่สุดเท่านั้น (ที่มาก่อน)

┌─────────────────────────────────────────────────────────────┐
│ ขั้นตอนที่ 3: ตรวจสอบว่าถึงจุดหมายหรือยัง                   │
└─────────────────────────────────────────────────────────────┘

   3.1 เปรียบเทียบจุดปัจจุบันกับจุดหมาย
       → ถ้า current == end → เจอแล้ว! 🎉
   
   3.2 คืนค่าผลลัพธ์
       → return (path, total_distance, total_energy)
       → ตัวอย่าง: (["กรุงเทพ","ชลบุรี","ระยอง"], 150, 95)
   
   💡 ทำไมเส้นทางนี้ถึงสั้นที่สุด?
      เพราะเราเลือกจุดที่มีต้นทุนต่ำที่สุดเสมอ
      เมื่อถึงจุดหมาย = เส้นทางนี้ดีที่สุดแน่นอน

┌─────────────────────────────────────────────────────────────┐
│ ขั้นตอนที่ 4: สำรวจจุดข้างเคียง (Explore Neighbors)         │
└─────────────────────────────────────────────────────────────┘

   4.1 ดึงรายการจุดข้างเคียงทั้งหมดของจุดปัจจุบัน
       → จาก edges dictionary
       → ตัวอย่าง: [("ระยอง", 70, 45), ("สมุทรปราการ", 60, 40)]
   
   4.2 วนลูปตรวจสอบแต่ละจุดข้างเคียง
       
       สำหรับแต่ละ neighbor:
       
       a) ตรวจสอบว่าเคยเยี่ยมชมหรือไม่
          → ถ้าเคยเยี่ยมชม → ข้ามไป
          → ถ้ายังไม่เคย → คำนวณต่อ
       
       b) คำนวณค่าใหม่
          new_distance = total_distance + distance_to_neighbor
          new_energy = total_energy + energy_to_neighbor
          
          ตัวอย่าง:
          → ปัจจุบันที่ "ชลบุรี" (distance=80, energy=50)
          → ไป "ระยอง" (distance=70, energy=45)
          → new_distance = 80 + 70 = 150
          → new_energy = 50 + 45 = 95
       
       c) คำนวณต้นทุนตามโหมดที่เลือก
          → ถ้าเลือก 'distance': new_cost = new_distance
          → ถ้าเลือก 'energy': new_cost = new_energy
       
       d) สร้างเส้นทางใหม่
          new_path = path + [neighbor]
          → ตัวอย่าง: ["กรุงเทพ","ชลบุรี"] + ["ระยอง"]
          → ได้: ["กรุงเทพ","ชลบุรี","ระยอง"]
       
       e) ใส่เข้า Priority Queue
          heappush(pq, (new_cost, neighbor, new_path, 
                        new_distance, new_energy))
   
   💡 ทำไมต้องคำนวณทุกจุดข้างเคียง?
      เพราะเราไม่รู้ว่าเส้นทางไหนจะดีที่สุด
      ต้องพิจารณาทุกทางเลือกที่เป็นไปได้

┌─────────────────────────────────────────────────────────────┐
│ ขั้นตอนที่ 5: วนกลับไปขั้นตอนที่ 2                          │
└─────────────────────────────────────────────────────────────┘

   5.1 กลับไปดึงจุดที่มีต้นทุนต่ำที่สุดจาก Queue อีกครั้ง
   5.2 ทำซ้ำจนกว่าจะถึงจุดหมาย หรือ Queue ว่าง

═══════════════════════════════════════════════════════════════

📊 ตัวอย่างการทำงานแบบละเอียด:

   กราฟตัวอย่าง:
   
        กรุงเทพ
       /      \
     50       80
     /          \
   นครปฐม --- ชลบุรี
     |    60     |
    35           70
     |            |
   ราชบุรี      ระยอง

   หาเส้นทางจาก "กรุงเทพ" ไป "ระยอง" (โหมด: distance)

   ─────────────────────────────────────────────────────────

   🔄 รอบที่ 1:
   
   Queue: [(0, "กรุงเทพ", ["กรุงเทพ"], 0, 0)]
   Visited: {}
   
   → ดึง: (0, "กรุงเทพ", ["กรุงเทพ"], 0, 0)
   → เพิ่ม "กรุงเทพ" เข้า visited
   → ตรวจสอบข้างเคียง:
     • นครปฐม: cost = 0 + 50 = 50
     • ชลบุรี: cost = 0 + 80 = 80
   
   Queue: [(50, "นครปฐม", [...], 50, 30),
           (80, "ชลบุรี", [...], 80, 50)]
   Visited: {"กรุงเทพ"}

   ─────────────────────────────────────────────────────────

   🔄 รอบที่ 2:
   
   → ดึง: (50, "นครปฐม", ["กรุงเทพ","นครปฐม"], 50, 30)
   → เพิ่ม "นครปฐม" เข้า visited
   → ตรวจสอบข้างเคียง:
     • กรุงเทพ: ข้าม (visited แล้ว)
     • ชลบุรี: cost = 50 + 60 = 110
     • ราชบุรี: cost = 50 + 35 = 85
   
   Queue: [(80, "ชลบุรี", [...], 80, 50),
           (85, "ราชบุรี", [...], 85, 65),
           (110, "ชลบุรี", [...], 110, 70)]
   Visited: {"กรุงเทพ", "นครปฐม"}

   ─────────────────────────────────────────────────────────

   🔄 รอบที่ 3:
   
   → ดึง: (80, "ชลบุรี", ["กรุงเทพ","ชลบุรี"], 80, 50)
   → เพิ่ม "ชลบุรี" เข้า visited
   → ตรวจสอบข้างเคียง:
     • กรุงเทพ: ข้าม (visited แล้ว)
     • ระยอง: cost = 80 + 70 = 150 ✓
   
   Queue: [(85, "ราชบุรี", [...], 85, 65),
           (110, "ชลบุรี", [...], 110, 70),
           (150, "ระยอง", [...], 150, 95)]
   Visited: {"กรุงเทพ", "นครปฐม", "ชลบุรี"}

   ─────────────────────────────────────────────────────────

   🔄 รอบที่ 4:
   
   → ดึง: (85, "ราชบุรี", [...], 85, 65)
   → เพิ่ม "ราชบุรี" เข้า visited
   → ไม่มีเส้นทางไปจุดใหม่

   ─────────────────────────────────────────────────────────

   🔄 รอบที่ 5:
   
   → ดึง: (110, "ชลบุรี", [...], 110, 70)
   → ข้าม! เพราะ "ชลบุรี" อยู่ใน visited แล้ว

   ─────────────────────────────────────────────────────────

   🔄 รอบที่ 6:
   
   → ดึง: (150, "ระยอง", ["กรุงเทพ","ชลบุรี","ระยอง"], 150, 95)
   → เพิ่ม "ระยอง" เข้า visited
   → ตรวจสอบ: current == end? ใช่! 🎉
   
   ✅ เจอเส้นทาง!
   → เส้นทาง: กรุงเทพ → ชลบุรี → ระยอง
   → ระยะทาง: 150 กม.
   → พลังงาน: 95 หน่วย

═══════════════════════════════════════════════════════════════

🔧 โครงสร้างข้อมูลและเหตุผล:

   1. Priority Queue (heapq)
      → ทำไมใช้: เพื่อเลือกจุดที่มีต้นทุนต่ำที่สุดอย่างรวดเร็ว
      → ประสิทธิภาพ: O(log n) สำหรับ push/pop
      → ทางเลือกอื่น: ถ้าใช้ list ธรรมดา จะช้ากว่า O(n)

   2. Set (visited)
      → ทำไมใช้: ตรวจสอบว่าเคยเยี่ยมชมหรือไม่ใน O(1)
      → ป้องกัน: การตรวจสอบจุดเดียวกันซ้ำ
      → ทางเลือกอื่น: ถ้าใช้ list จะช้ากว่า O(n)

   3. Dictionary (edges)
      → ทำไมใช้: เข้าถึงจุดข้างเคียงได้เร็ว O(1)
      → โครงสร้าง: {node: [(neighbor, distance, energy), ...]}
      → ทางเลือกอื่น: Adjacency Matrix ใช้หน่วยความจำมากกว่า

   4. List (path)
      → ทำไมใช้: เก็บลำดับเส้นทางที่ผ่านมา
      → สร้างใหม่: ทุกครั้งที่เพิ่มจุด (immutable approach)
      → ข้อดี: ไม่ต้องกังวลเรื่อง reference ซ้ำ

═══════════════════════════════════════════════════════════════

⚡ การวิเคราะห์ประสิทธิภาพ:

   Time Complexity: O((V + E) log V)
   
   → V = จำนวนจุด (Vertices)
   → E = จำนวนเส้นทาง (Edges)
   → log V มาจาก heap operations
   
   อธิบาย:
   • ตรวจสอบทุกจุด: O(V)
   • ตรวจสอบทุกเส้นทาง: O(E)
   • แต่ละครั้งใช้ heap: O(log V)
   • รวม: O((V + E) log V)

   Space Complexity: O(V)
   
   → เก็บ visited set: O(V)
   → เก็บ priority queue: O(V) ในกรณีเลวร่าย
   → เก็บ path: O(V) ในกรณีเลวร่าย

═══════════════════════════════════════════════════════════════

💡 เคล็ดลับการใช้งาน:

   1. เหมาะกับกราฟที่มีน้ำหนักเป็นบวก
   2. ถ้ามีน้ำหนักติดลบ ใช้ Bellman-Ford แทน
   3. ถ้าต้องการหาเส้นทางทั้งหมด ใช้ Floyd-Warshall
   4. สำหรับกราฟขนาดใหญ่ ใช้ A* (เพิ่ม heuristic)

═══════════════════════════════════════════════════════════════
"""
        
        # สร้าง dialog แสดงข้อมูล
        dialog = QDialog(self)
        dialog.setWindowTitle("📖 Dijkstra's Algorithm - คู่มือการทำงานอย่างละเอียด")
        dialog.setModal(True)
        dialog.resize(900, 700)
        
        # ตั้งค่าสไตล์ของ dialog ตาม Dark Mode
        if self.dark_mode:
            dialog.setStyleSheet("""
                QDialog {
                    background-color: #1e1e1e;
                }
                QTextEdit {
                    background-color: #2d2d2d;
                    border: 2px solid #4CAF50;
                    border-radius: 8px;
                    padding: 15px;
                    font-family: 'Courier New', monospace;
                    color: #e0e0e0;
                }
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 10px 30px;
                    font-size: 14px;
                    font-weight: bold;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
                QLabel {
                    color: #e0e0e0;
                }
            """)
        else:
            dialog.setStyleSheet("""
                QDialog {
                    background-color: #f5f5f5;
                }
                QTextEdit {
                    background-color: white;
                    border: 2px solid #4CAF50;
                    border-radius: 8px;
                    padding: 15px;
                    font-family: 'Courier New', monospace;
                }
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 10px 30px;
                    font-size: 14px;
                    font-weight: bold;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
            """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # หัวข้อ
        title_label = QLabel("📚 Dijkstra's Algorithm")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("color: #4CAF50; padding: 10px; background-color: white; border-radius: 8px;")
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("คู่มือการทำงานอย่างละเอียด - อัลกอริทึมหาเส้นทางที่สั้นที่สุด")
        subtitle_label.setFont(QFont("Arial", 11))
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("color: #666; padding: 5px;")
        layout.addWidget(subtitle_label)
        
        # เนื้อหา
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setFont(QFont("Courier New", 10))
        text_edit.setText(info_text)
        layout.addWidget(text_edit)
        
        # ปุ่มปิด
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_button = QPushButton("✓ ปิดหน้าต่าง")
        close_button.setFixedWidth(150)
        close_button.clicked.connect(dialog.close)
        button_layout.addWidget(close_button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def filter_table(self):
        """กรองข้อมูลในตารางตามคำค้นหา"""
        search_text = self.search_input.text().lower()
        
        for row in range(self.graph_table.rowCount()):
            show_row = False
            
            # ตรวจสอบทุกคอลัมน์
            for col in range(self.graph_table.columnCount()):
                item = self.graph_table.item(row, col)
                if item and search_text in item.text().lower():
                    show_row = True
                    break
            
            self.graph_table.setRowHidden(row, not show_row)
    
    def add_to_search_history(self, start, end, optimize, distance, energy):
        """เพิ่มการค้นหาเข้าประวัติ"""
        history_item = {
            'start': start,
            'end': end,
            'optimize': optimize,
            'distance': distance,
            'energy': energy,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # เพิ่มที่ด้านหน้า
        self.search_history.insert(0, history_item)
        
        # เก็บแค่ 10 รายการล่าสุด
        if len(self.search_history) > 10:
            self.search_history = self.search_history[:10]
    
    def show_search_history(self):
        """แสดงประวัติการค้นหา"""
        if not self.search_history:
            QMessageBox.information(self, "ประวัติการค้นหา", "ยังไม่มีประวัติการค้นหา")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("📜 ประวัติการค้นหา (10 รายการล่าสุด)")
        dialog.setModal(True)
        dialog.resize(700, 500)
        
        # ตั้งค่า Dark Mode
        if self.dark_mode:
            dialog.setStyleSheet(AppStyles.get_dialog_dark_style())
        else:
            dialog.setStyleSheet(AppStyles.get_dialog_light_style())
        
        layout = QVBoxLayout()
        
        # สร้างตาราง
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["เวลา", "จาก", "ไปยัง", "โหมด", "ระยะทาง", "พลังงาน"])
        table.setRowCount(len(self.search_history))
        
        for i, item in enumerate(self.search_history):
            table.setItem(i, 0, QTableWidgetItem(item['timestamp']))
            table.setItem(i, 1, QTableWidgetItem(item['start']))
            table.setItem(i, 2, QTableWidgetItem(item['end']))
            table.setItem(i, 3, QTableWidgetItem('ระยะทาง' if item['optimize'] == 'distance' else 'พลังงาน'))
            table.setItem(i, 4, QTableWidgetItem(f"{item['distance']:.1f} กม."))
            table.setItem(i, 5, QTableWidgetItem(f"{item['energy']:.1f} หน่วย"))
        
        table.resizeColumnsToContents()
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.doubleClicked.connect(lambda: self.load_from_history(table.currentRow(), dialog))
        
        layout.addWidget(QLabel("💡 คลิกสองครั้งเพื่อโหลดการค้นหา"))
        layout.addWidget(table)
        
        # ปุ่มปิด
        close_button = QPushButton("ปิด")
        close_button.clicked.connect(dialog.close)
        layout.addWidget(close_button)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def load_from_history(self, row, dialog):
        """โหลดการค้นหาจากประวัติ"""
        if 0 <= row < len(self.search_history):
            item = self.search_history[row]
            
            # ตั้งค่า combo boxes
            self.start_combo.setCurrentText(item['start'])
            self.end_combo.setCurrentText(item['end'])
            
            # ตั้งค่าโหมด
            if item['optimize'] == 'distance':
                self.distance_radio.setChecked(True)
            else:
                self.energy_radio.setChecked(True)
            
            dialog.close()
            
            # ค้นหาอัตโนมัติ
            self.find_path()
    
    def load_recent_files(self):
        """โหลดรายการไฟล์ล่าสุดจากไฟล์"""
        try:
            import os
            recent_file = os.path.expanduser('~/.route_analyzer_recent.json')
            if os.path.exists(recent_file):
                with open(recent_file, 'r', encoding='utf-8') as f:
                    self.recent_files = json.load(f)
        except:
            self.recent_files = []
    
    def save_recent_files(self):
        """บันทึกรายการไฟล์ล่าสุด"""
        try:
            import os
            recent_file = os.path.expanduser('~/.route_analyzer_recent.json')
            with open(recent_file, 'w', encoding='utf-8') as f:
                json.dump(self.recent_files, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def add_to_recent_files(self, file_path):
        """เพิ่มไฟล์เข้ารายการล่าสุด"""
        # ลบถ้ามีอยู่แล้ว
        if file_path in self.recent_files:
            self.recent_files.remove(file_path)
        
        # เพิ่มที่ด้านหน้า
        self.recent_files.insert(0, file_path)
        
        # เก็บแค่ 5 ไฟล์
        if len(self.recent_files) > 5:
            self.recent_files = self.recent_files[:5]
        
        self.save_recent_files()
    
    def show_recent_files(self):
        """แสดงรายการไฟล์ล่าสุด"""
        if not self.recent_files:
            QMessageBox.information(self, "ไฟล์ล่าสุด", "ยังไม่มีไฟล์ล่าสุด")
            return
        
        menu = QMenu(self)
        if self.dark_mode:
            menu.setStyleSheet("""
                QMenu {
                    background-color: #2d2d2d;
                    border: 2px solid #4CAF50;
                    border-radius: 5px;
                    padding: 5px;
                    color: #e0e0e0;
                }
                QMenu::item {
                    padding: 8px 20px;
                }
                QMenu::item:selected {
                    background-color: #4CAF50;
                    color: white;
                }
            """)
        else:
            menu.setStyleSheet("""
                QMenu {
                    background-color: white;
                    border: 2px solid #607D8B;
                    border-radius: 5px;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 8px 20px;
                }
                QMenu::item:selected {
                    background-color: #607D8B;
                    color: white;
                }
            """)
        
        import os
        for file_path in self.recent_files:
            if os.path.exists(file_path):
                file_name = os.path.basename(file_path)
                action = QAction(f"📄 {file_name}", self)
                action.triggered.connect(lambda checked, fp=file_path: self.load_recent_file(fp))
                menu.addAction(action)
        
        if menu.actions():
            menu.exec(self.recent_button.mapToGlobal(self.recent_button.rect().bottomLeft()))
        else:
            QMessageBox.information(self, "ไฟล์ล่าสุด", "ไม่พบไฟล์ที่บันทึกไว้")
    
    def load_recent_file(self, file_path):
        """โหลดไฟล์จากรายการล่าสุด"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # สร้างกราฟใหม่
            self.graph = Graph()
            
            # เพิ่มเส้นทาง
            for edge in data["edges"]:
                self.graph.add_edge(
                    edge["from"],
                    edge["to"],
                    edge["distance"],
                    edge["energy"]
                )
            
            # อัพเดท UI
            self.update_combo_boxes()
            self.update_graph_table()
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"โหลดไฟล์สำเร็จ!\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถโหลดไฟล์ได้\n{str(e)}")
    
    def show_import_menu(self):
        """แสดงเมนู Import"""
        menu = QMenu(self)
        if self.dark_mode:
            menu.setStyleSheet("""
                QMenu {
                    background-color: #2d2d2d;
                    border: 2px solid #4CAF50;
                    border-radius: 5px;
                    padding: 5px;
                    color: #e0e0e0;
                }
                QMenu::item {
                    padding: 8px 20px;
                }
                QMenu::item:selected {
                    background-color: #4CAF50;
                    color: white;
                }
            """)
        else:
            menu.setStyleSheet("""
                QMenu {
                    background-color: white;
                    border: 2px solid #009688;
                    border-radius: 5px;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 8px 20px;
                }
                QMenu::item:selected {
                    background-color: #009688;
                    color: white;
                }
            """)
        
        import_json = QAction("📄 Import จาก JSON", self)
        import_json.triggered.connect(self.import_json)
        menu.addAction(import_json)
        
        import_csv = QAction("📊 Import จาก CSV", self)
        import_csv.triggered.connect(self.import_csv)
        menu.addAction(import_csv)
        
        import_excel = QAction("📗 Import จาก Excel", self)
        import_excel.triggered.connect(self.import_excel)
        menu.addAction(import_excel)
        
        # แสดงเมนูที่ตำแหน่งปุ่ม
        menu.exec(self.import_button.mapToGlobal(self.import_button.rect().bottomLeft()))
    
    def export_pdf(self):
        """Export รายงานเป็น PDF"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, "บันทึก PDF", f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", 
                "PDF Files (*.pdf)"
            )
            
            if not file_path:
                return
            
            # ลงทะเบียนฟอนต์ไทย
            try:
                pdfmetrics.registerFont(TTFont('Garuda', '/usr/share/fonts/truetype/tlwg/Garuda.ttf'))
                thai_font = 'Garuda'
            except:
                thai_font = 'Helvetica'
            
            # สร้าง PDF
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # สร้าง custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontName=thai_font,
                fontSize=24,
                textColor=colors.HexColor('#4CAF50'),
                spaceAfter=30,
                alignment=1  # Center
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontName=thai_font,
                fontSize=16,
                textColor=colors.HexColor('#2196F3'),
                spaceAfter=12
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontName=thai_font,
                fontSize=12,
                spaceAfter=12
            )
            
            # หัวข้อ
            story.append(Paragraph("Intelligent Path Finder", title_style))
            story.append(Paragraph("Route Analysis Report", heading_style))
            story.append(Spacer(1, 0.2*inch))
            
            # ข้อมูลทั่วไป
            story.append(Paragraph(f"Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            story.append(Paragraph(f"Developer: Jack_iT", normal_style))
            story.append(Paragraph(f"Email: Sitthidet.SR@gmail.com", normal_style))
            story.append(Spacer(1, 0.3*inch))
            
            # ผลลัพธ์การค้นหา
            if self.result_text.toPlainText():
                story.append(Paragraph("Search Results", heading_style))
                result_text = self.result_text.toPlainText()
                for line in result_text.split('\n')[:20]:  # จำกัด 20 บรรทัดแรก
                    if line.strip():
                        story.append(Paragraph(line, normal_style))
                story.append(Spacer(1, 0.3*inch))
            
            # ตารางข้อมูลเส้นทาง
            story.append(Paragraph("All Routes Data", heading_style))
            
            # สร้างข้อมูลตาราง
            table_data = [['From', 'To', 'Distance (km)', 'Energy (units)']]
            
            for row in range(min(self.graph_table.rowCount(), 30)):  # จำกัด 30 แถว
                row_data = []
                for col in range(4):
                    item = self.graph_table.item(row, col)
                    row_data.append(item.text() if item else '')
                table_data.append(row_data)
            
            # สร้างตาราง
            table = Table(table_data, colWidths=[2*inch, 2*inch, 1.5*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            story.append(Spacer(1, 0.5*inch))
            
            # Footer
            story.append(Paragraph("© 2025 Jack_iT. All Rights Reserved.", normal_style))
            
            # สร้าง PDF
            doc.build(story)
            
            QMessageBox.information(self, "สำเร็จ", 
                                   f"Export PDF สำเร็จ!\nไฟล์: {file_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถ Export PDF ได้\n{str(e)}\n\nกรุณาติดตั้ง: pip install reportlab")
    
    def import_json(self):
        """Import ข้อมูลจาก JSON (เพิ่มเข้าไปในข้อมูลเดิม)"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "เลือกไฟล์ JSON", "", "JSON Files (*.json)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            count = 0
            errors = []
            
            # รองรับทั้ง 2 รูปแบบ
            routes = data.get("routes", data.get("edges", []))
            
            for idx, route in enumerate(routes, start=1):
                try:
                    from_node = route.get("from", route.get("from_node", "")).strip()
                    to_node = route.get("to", route.get("to_node", "")).strip()
                    distance = float(route.get("distance", 0))
                    energy = float(route.get("energy", 0))
                    
                    if from_node and to_node and distance > 0 and energy > 0:
                        self.graph.add_edge(from_node, to_node, distance, energy)
                        count += 1
                    else:
                        errors.append(f"รายการ {idx}: ข้อมูลไม่ถูกต้อง")
                except (ValueError, KeyError, TypeError) as e:
                    errors.append(f"รายการ {idx}: {str(e)}")
            
            # อัพเดท UI
            self.update_combo_boxes()
            self.update_graph_table()
            
            message = f"Import สำเร็จ {count} เส้นทาง"
            if errors:
                message += f"\n\nข้อผิดพลาด {len(errors)} รายการ:\n" + "\n".join(errors[:5])
                if len(errors) > 5:
                    message += f"\n... และอีก {len(errors)-5} รายการ"
            
            QMessageBox.information(self, "Import JSON", message)
            
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถอ่านไฟล์ JSON ได้\n{str(e)}")
    
    def import_excel(self):
        """Import ข้อมูลจาก Excel"""
        try:
            from openpyxl import load_workbook
            
            file_path, _ = QFileDialog.getOpenFileName(
                self, "เลือกไฟล์ Excel", "", "Excel Files (*.xlsx *.xls)"
            )
            
            if not file_path:
                return
            
            wb = load_workbook(file_path)
            ws = wb.active
            
            count = 0
            errors = []
            
            # ข้าม header row
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row or len(row) < 4:
                    continue
                
                try:
                    from_node = str(row[0]).strip() if row[0] else None
                    to_node = str(row[1]).strip() if row[1] else None
                    distance = float(row[2]) if row[2] else None
                    energy = float(row[3]) if row[3] else None
                    
                    if from_node and to_node and distance and energy and distance > 0 and energy > 0:
                        self.graph.add_edge(from_node, to_node, distance, energy)
                        count += 1
                    else:
                        errors.append(f"แถว {row_num}: ข้อมูลไม่ถูกต้อง")
                except (ValueError, TypeError) as e:
                    errors.append(f"แถว {row_num}: {str(e)}")
            
            # อัพเดท UI
            self.update_combo_boxes()
            self.update_graph_table()
            
            message = f"Import สำเร็จ {count} เส้นทาง"
            if errors:
                message += f"\n\nข้อผิดพลาด {len(errors)} รายการ:\n" + "\n".join(errors[:5])
                if len(errors) > 5:
                    message += f"\n... และอีก {len(errors)-5} รายการ"
            
            QMessageBox.information(self, "Import Excel", message)
            
        except Exception as e:
            QMessageBox.critical(self, "ข้อผิดพลาด", 
                               f"ไม่สามารถอ่านไฟล์ Excel ได้\n{str(e)}\n\nกรุณาติดตั้ง: pip install openpyxl")
    
    def toggle_maximize(self):
        """สลับระหว่างขยายเต็มจอและขนาดปกติ"""
        if self.isMaximized():
            self.showNormal()
            self.maximize_button.setText("⛶ ขยายเต็มจอ")
        else:
            self.showMaximized()
            self.maximize_button.setText("🗗 ขนาดปกติ")
    
    def keyPressEvent(self, event):
        """จัดการ keyboard events"""
        # F11 = Toggle Fullscreen
        if event.key() == Qt.Key.Key_F11:
            self.toggle_maximize()
        # ESC = Exit Fullscreen
        elif event.key() == Qt.Key.Key_Escape and self.isMaximized():
            self.showNormal()
            self.maximize_button.setText("⛶ ขยายเต็มจอ")
        else:
            super().keyPressEvent(event)
