class AppStyles:
    
    @staticmethod
    def get_dark_mode_stylesheet():
        return """
            QMainWindow {
                background-color: #1e1e1e;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #e0e0e0;
            }
            QScrollArea {
                border: none;
                background-color: #1e1e1e;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #2d2d2d;
                color: #e0e0e0;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #4CAF50;
            }
            QComboBox {
                padding: 5px;
                border: 1px solid #555;
                border-radius: 4px;
                background-color: #2d2d2d;
                color: #e0e0e0;
            }
            QComboBox:hover {
                border: 1px solid #4CAF50;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #e0e0e0;
                selection-background-color: #4CAF50;
            }
            QRadioButton {
                padding: 5px;
                color: #e0e0e0;
            }
            QLineEdit {
                padding: 5px;
                border: 1px solid #555;
                border-radius: 4px;
                background-color: #2d2d2d;
                color: #e0e0e0;
            }
            QTableWidget {
                border: 1px solid #444;
                border-radius: 4px;
                background-color: #2d2d2d;
                gridline-color: #444;
                color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
                color: white;
            }
            QHeaderView::section {
                background-color: #3d3d3d;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #4CAF50;
                font-weight: bold;
                color: #e0e0e0;
            }
            QTextEdit {
                border: 1px solid #444;
                border-radius: 4px;
                background-color: #2d2d2d;
                padding: 5px;
                color: #e0e0e0;
            }
            QLabel {
                color: #e0e0e0;
            }
        """

    @staticmethod
    def get_light_mode_stylesheet():
        return """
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
        """

    @staticmethod
    def get_sidebar_dark_style():
        return """
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #2d2d2d, stop:1 #1e1e1e);
                border-right: 3px solid #4CAF50;
            }
            QPushButton {
                text-align: left;
                padding: 10px 12px;
                border: none;
                border-radius: 5px;
                background-color: #3d3d3d;
                color: #81c784;
                font-size: 12px;
                margin: 2px;
                border-left: 3px solid transparent;
            }
            QPushButton:hover {
                background-color: #4CAF50;
                color: white;
                border-left: 3px solid #81c784;
            }
            QPushButton:pressed {
                background-color: #388e3c;
                color: white;
            }
            QLabel {
                color: #81c784;
                font-weight: bold;
                padding: 8px 12px;
                font-size: 10px;
                background-color: transparent;
                margin-top: 5px;
            }
        """

    @staticmethod
    def get_sidebar_light_style():
        return """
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
        """

    @staticmethod
    def get_footer_dark_style():
        return """
            QLabel {
                padding: 8px;
                font-size: 10px;
                color: #888;
                background-color: transparent;
            }
        """

    @staticmethod
    def get_footer_light_style():
        return """
            QLabel {
                padding: 8px;
                font-size: 10px;
                color: #666;
                background-color: transparent;
            }
        """

    @staticmethod
    def get_dialog_dark_style():
        return """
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
        """

    @staticmethod
    def get_dialog_light_style():
        return """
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
        """
