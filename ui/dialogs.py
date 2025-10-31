from PyQt6.QtWidgets import (QDialog, QLineEdit, QFormLayout, QDialogButtonBox,
                              QMessageBox, QVBoxLayout, QLabel, QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class AddEdgeDialog(QDialog):
    
    def __init__(self, parent=None, edit_mode=False, initial_data=None):
        super().__init__(parent)
        self.setWindowTitle("แก้ไขเส้นทาง" if edit_mode else "เพิ่มเส้นทางใหม่")
        self.setModal(True)
        self.edit_mode = edit_mode
        
        layout = QFormLayout()
        
        self.from_input = QLineEdit()
        self.from_input.setPlaceholderText("เช่น กรุงเทพ")
        if edit_mode and initial_data:
            self.from_input.setText(initial_data[0])
            self.from_input.setReadOnly(True)
        layout.addRow("จุดเริ่มต้น:", self.from_input)
        
        self.to_input = QLineEdit()
        self.to_input.setPlaceholderText("เช่น เชียงใหม่")
        if edit_mode and initial_data:
            self.to_input.setText(initial_data[1])
            self.to_input.setReadOnly(True)
        layout.addRow("จุดปลายทาง:", self.to_input)
        
        self.distance_input = QLineEdit()
        self.distance_input.setPlaceholderText("เช่น 100")
        if edit_mode and initial_data:
            self.distance_input.setText(str(initial_data[2]))
        layout.addRow("ระยะทาง (กม.):", self.distance_input)
        
        self.energy_input = QLineEdit()
        self.energy_input.setPlaceholderText("เช่น 65")
        if edit_mode and initial_data:
            self.energy_input.setText(str(initial_data[3]))
        layout.addRow("พลังงาน (หน่วย):", self.energy_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                    QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        try:
            from_node = self.from_input.text().strip()
            to_node = self.to_input.text().strip()
            distance = float(self.distance_input.text().strip())
            energy = float(self.energy_input.text().strip())
            
            # Validate ข้อมูล
            if not from_node or not to_node:
                return None
            if from_node == to_node:
                QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง",
                                    "จุดเริ่มต้นและจุดปลายทางต้องไม่เหมือนกัน!")
                return None
            if distance <= 0 or energy <= 0:
                return None
            if distance > 10000:
                QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง",
                                    "ระยะทางต้องไม่เกิน 10,000 กิโลเมตร!")
                return None
            if energy > 10000:
                QMessageBox.warning(self, "ข้อมูลไม่ถูกต้อง",
                                    "พลังงานต้องไม่เกิน 10,000 หน่วย!")
                return None
            
            return from_node, to_node, distance, energy
        except ValueError:
            return None


class RemoveEdgeDialog(QDialog):
    
    def __init__(self, graph, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ลบเส้นทาง")
        self.setModal(True)
        self.graph = graph
        
        layout = QVBoxLayout()
        
        label = QLabel("เลือกเส้นทางที่ต้องการลบ:")
        layout.addWidget(label)
        
        self.edge_combo = QComboBox()
        edges = []
        visited = set()
        
        for node in graph.get_all_nodes():
            for neighbor, distance, energy in graph.get_edges_from(node):
                edge_key = tuple(sorted([node, neighbor]))
                if edge_key not in visited:
                    edges.append(f"{node} ↔ {neighbor} ({distance:.1f} กม., {energy:.1f} หน่วย)")
                    visited.add(edge_key)
        
        if not edges:
            edges.append("ไม่มีเส้นทางในระบบ")
        
        self.edge_combo.addItems(edges)
        layout.addWidget(self.edge_combo)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                    QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_selected_edge(self):
        text = self.edge_combo.currentText()
        if "ไม่มีเส้นทาง" in text:
            return None
        
        # Parse "จุด1 ↔ จุด2 (ระยะทาง, พลังงาน)"
        parts = text.split(" ↔ ")
        if len(parts) == 2:
            from_node = parts[0].strip()
            to_node = parts[1].split(" (")[0].strip()
            return from_node, to_node
        return None
