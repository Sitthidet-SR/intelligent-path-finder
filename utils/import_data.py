import csv
from PyQt6.QtWidgets import QMessageBox


class DataImporter:
    
    @staticmethod
    def import_csv(file_path, graph, parent=None):
        try:
            count = 0
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                next(reader)  # ข้าม header
                
                for row in reader:
                    if len(row) >= 4:
                        try:
                            from_node = row[0].strip()
                            to_node = row[1].strip()
                            distance = float(row[2])
                            energy = float(row[3])
                            
                            if from_node and to_node and distance > 0 and energy > 0:
                                graph.add_edge(from_node, to_node, distance, energy)
                                count += 1
                        except (ValueError, IndexError):
                            continue
            
            if parent:
                QMessageBox.information(parent, "สำเร็จ",
                                       f"Import สำเร็จ!\nเพิ่มเส้นทาง {count} รายการ")
            return True, count
        except Exception as e:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    f"ไม่สามารถ Import CSV ได้\n{str(e)}")
            return False, 0
    
    @staticmethod
    def import_excel(file_path, graph, parent=None):
        try:
            import pandas as pd
            
            df = pd.read_excel(file_path)
            count = 0
            
            # ตรวจสอบว่ามีคอลัมน์ที่จำเป็น
            required_cols = ['จาก', 'ไปยัง', 'ระยะทาง (กม.)', 'พลังงาน (หน่วย)']
            if not all(col in df.columns for col in required_cols):
                # ลองใช้ชื่อคอลัมน์ภาษาอังกฤษ
                required_cols = ['from', 'to', 'distance', 'energy']
                if not all(col in df.columns for col in required_cols):
                    if parent:
                        QMessageBox.warning(parent, "ข้อผิดพลาด",
                                           "ไฟล์ Excel ต้องมีคอลัมน์: จาก, ไปยัง, ระยะทาง (กม.), พลังงาน (หน่วย)")
                    return False, 0
            
            for _, row in df.iterrows():
                try:
                    if 'จาก' in df.columns:
                        from_node = str(row['จาก']).strip()
                        to_node = str(row['ไปยัง']).strip()
                        distance = float(row['ระยะทาง (กม.)'])
                        energy = float(row['พลังงาน (หน่วย)'])
                    else:
                        from_node = str(row['from']).strip()
                        to_node = str(row['to']).strip()
                        distance = float(row['distance'])
                        energy = float(row['energy'])
                    
                    if from_node and to_node and distance > 0 and energy > 0:
                        graph.add_edge(from_node, to_node, distance, energy)
                        count += 1
                except (ValueError, KeyError):
                    continue
            
            if parent:
                QMessageBox.information(parent, "สำเร็จ",
                                       f"Import สำเร็จ!\nเพิ่มเส้นทาง {count} รายการ")
            return True, count
        except ImportError:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    "ไม่สามารถ Import Excel ได้\nกรุณาติดตั้ง: pip install pandas openpyxl")
            return False, 0
        except Exception as e:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    f"ไม่สามารถ Import Excel ได้\n{str(e)}")
            return False, 0
    
    @staticmethod
    def validate_route_data(from_node, to_node, distance, energy):
        if not from_node or not to_node:
            return False, "จุดเริ่มต้นและจุดปลายทางต้องไม่ว่าง"
        
        if from_node == to_node:
            return False, "จุดเริ่มต้นและจุดปลายทางต้องไม่เหมือนกัน"
        
        if distance <= 0:
            return False, "ระยะทางต้องมากกว่า 0"
        
        if energy <= 0:
            return False, "พลังงานต้องมากกว่า 0"
        
        if distance > 10000:
            return False, "ระยะทางต้องไม่เกิน 10,000 กิโลเมตร"
        
        if energy > 10000:
            return False, "พลังงานต้องไม่เกิน 10,000 หน่วย"
        
        return True, ""
