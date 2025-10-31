import csv
from datetime import datetime
from PyQt6.QtWidgets import QMessageBox


class DataExporter:
    
    @staticmethod
    def export_graph_image(figure, file_path, parent=None):
        try:
            figure.savefig(file_path, dpi=300, bbox_inches='tight',
                          facecolor='white', edgecolor='none')
            if parent:
                QMessageBox.information(parent, "สำเร็จ",
                                       f"บันทึกรูปภาพสำเร็จ!\nไฟล์: {file_path}")
            return True
        except Exception as e:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    f"ไม่สามารถบันทึกรูปภาพได้\n{str(e)}")
            return False
    
    @staticmethod
    def export_report_text(result_text, graph_table, file_path, parent=None):
        try:
            report = result_text if result_text else "ยังไม่มีผลลัพธ์\nกรุณาค้นหาเส้นทางก่อน"
            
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
            for row in range(graph_table.rowCount()):
                from_node = graph_table.item(row, 0).text()
                to_node = graph_table.item(row, 1).text()
                distance = graph_table.item(row, 2).text()
                energy = graph_table.item(row, 3).text()
                full_report += f"{from_node} ↔ {to_node}: {distance} กม., {energy} หน่วย\n"
            
            full_report += f"\n{'='*70}\n"
            full_report += "© 2025 Jack_iT. All Rights Reserved.\n"
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(full_report)
            
            if parent:
                QMessageBox.information(parent, "สำเร็จ",
                                       f"บันทึกรายงานสำเร็จ!\nไฟล์: {file_path}")
            return True
        except Exception as e:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    f"ไม่สามารถบันทึกรายงานได้\n{str(e)}")
            return False
    
    @staticmethod
    def export_csv(graph_table, file_path, parent=None):
        try:
            with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['จาก', 'ไปยัง', 'ระยะทาง (กม.)', 'พลังงาน (หน่วย)'])
                
                for row in range(graph_table.rowCount()):
                    from_node = graph_table.item(row, 0).text()
                    to_node = graph_table.item(row, 1).text()
                    distance = graph_table.item(row, 2).text()
                    energy = graph_table.item(row, 3).text()
                    writer.writerow([from_node, to_node, distance, energy])
            
            if parent:
                QMessageBox.information(parent, "สำเร็จ",
                                       f"บันทึก CSV สำเร็จ!\nไฟล์: {file_path}")
            return True
        except Exception as e:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    f"ไม่สามารถบันทึก CSV ได้\n{str(e)}")
            return False
    
    @staticmethod
    def export_pdf(graph, result_text, graph_table, file_path, parent=None):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas as pdf_canvas
            from reportlab.lib.units import inch
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            # ลงทะเบียนฟอนต์ไทย
            try:
                pdfmetrics.registerFont(TTFont('Garuda', '/usr/share/fonts/truetype/tlwg/Garuda.ttf'))
                font_name = 'Garuda'
            except:
                font_name = 'Helvetica'
            
            c = pdf_canvas.Canvas(file_path, pagesize=A4)
            width, height = A4
            
            # หัวเรื่อง
            c.setFont(font_name, 16)
            c.drawString(1*inch, height - 1*inch, "Intelligent Path Finder")
            
            c.setFont(font_name, 12)
            c.drawString(1*inch, height - 1.3*inch, f"Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            c.drawString(1*inch, height - 1.5*inch, "Developer: Jack_iT")
            c.drawString(1*inch, height - 1.7*inch, "Email: Sitthidet.SR@gmail.com")
            
            # ผลลัพธ์
            y_position = height - 2.2*inch
            c.setFont(font_name, 14)
            c.drawString(1*inch, y_position, "Results:")
            
            y_position -= 0.3*inch
            c.setFont(font_name, 10)
            
            # เขียนผลลัพธ์
            if result_text:
                lines = result_text.split('\n')
                for line in lines[:20]:  # จำกัด 20 บรรทัด
                    if y_position < 1*inch:
                        c.showPage()
                        y_position = height - 1*inch
                    try:
                        c.drawString(1*inch, y_position, line[:80])
                    except:
                        c.drawString(1*inch, y_position, "...")
                    y_position -= 0.2*inch
            
            # ข้อมูลเส้นทาง
            if y_position < 3*inch:
                c.showPage()
                y_position = height - 1*inch
            
            c.setFont(font_name, 14)
            c.drawString(1*inch, y_position, "All Routes:")
            y_position -= 0.3*inch
            
            c.setFont(font_name, 10)
            for row in range(min(graph_table.rowCount(), 30)):  # จำกัด 30 รายการ
                if y_position < 1*inch:
                    c.showPage()
                    y_position = height - 1*inch
                
                from_node = graph_table.item(row, 0).text()
                to_node = graph_table.item(row, 1).text()
                distance = graph_table.item(row, 2).text()
                energy = graph_table.item(row, 3).text()
                
                try:
                    c.drawString(1*inch, y_position, f"{from_node} - {to_node}: {distance} km, {energy} units")
                except:
                    c.drawString(1*inch, y_position, "...")
                y_position -= 0.2*inch
            
            # Footer
            c.setFont(font_name, 8)
            c.drawString(1*inch, 0.5*inch, "© 2025 Jack_iT. All Rights Reserved.")
            
            c.save()
            
            if parent:
                QMessageBox.information(parent, "สำเร็จ",
                                       f"Export PDF สำเร็จ!\nไฟล์: {file_path}")
            return True
        except Exception as e:
            if parent:
                QMessageBox.critical(parent, "ข้อผิดพลาด",
                                    f"ไม่สามารถ Export PDF ได้\n{str(e)}\n\nกรุณาติดตั้ง: pip install reportlab")
            return False
