APP_STYLESHEET = """
QMainWindow {
    background: #f8fafc;
}

QDialog {
    background: #f8fafc;
}

QDialog QLabel {
    color: #111827;
}

QDialog#settingsDialog {
    background: #f8fafc;
}

QWidget {
    color: #111827;
    font-family: "Segoe UI";
    font-size: 14px;
}

#centralWidget {
    background: #f8fafc;
}

#headerTitle {
    font-size: 30px;
    font-weight: 700;
    color: #111827;
}

#statusLabel {
    color: #374151;
    font-size: 14px;
    font-weight: 600;
}

#footerPanel {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
}

QFrame[card="true"] {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
}

QFrame[dropzone="true"] {
    background: #eff6ff;
    border: 2px dashed #60a5fa;
    border-radius: 24px;
}

QFrame[dropzone="true"][active="true"] {
    background: #dbeafe;
    border: 2px dashed #2563eb;
}

QLabel[role="cardTitle"] {
    color: #111827;
    font-size: 20px;
    font-weight: 700;
}

QLabel[role="label"] {
    color: #374151;
    font-size: 14px;
    font-weight: 600;
}

QLabel[role="muted"] {
    color: #6b7280;
    font-size: 13px;
}

QLabel[role="dropTitle"] {
    color: #111827;
    font-size: 28px;
    font-weight: 700;
}

QLabel[role="dropSubtitle"] {
    color: #6b7280;
    font-size: 16px;
}

QLabel[role="metricValue"] {
    color: #111827;
    font-size: 15px;
    font-weight: 600;
}

QPushButton {
    min-height: 42px;
    max-height: 42px;
    padding: 0 16px;
    border-radius: 12px;
    border: 1px solid transparent;
    font-size: 14px;
    font-weight: 600;
    background: white;
    color: #111827;
}

QPushButton:hover {
    background: #f3f4f6;
}

QPushButton:pressed {
    background: #e5e7eb;
}

QPushButton[variant="primary"] {
    background: #2563eb;
    color: white;
    border: 1px solid #2563eb;
}

QPushButton[variant="primary"]:hover {
    background: #1d4ed8;
}

QPushButton[variant="primary"]:pressed {
    background: #1e40af;
}

QPushButton[variant="danger"] {
    background: #ef4444;
    color: white;
    border: 1px solid #ef4444;
}

QPushButton[variant="danger"]:hover {
    background: #dc2626;
}

QPushButton[variant="danger"]:pressed {
    background: #b91c1c;
}

QPushButton[variant="ghost"] {
    background: transparent;
    color: #4b5563;
    border: 1px solid transparent;
}

QPushButton[variant="ghost"]:hover {
    background: #eef2ff;
    color: #2563eb;
}

QPushButton[variant="outline"] {
    background: white;
    color: #2563eb;
    border: 1px solid #93c5fd;
}

QPushButton[variant="outline"]:hover {
    background: #eff6ff;
}

QComboBox,
QSpinBox,
QLineEdit,
QTableView,
QListWidget {
    background: white;
    color: #111827;
    border: 1px solid #d1d5db;
    border-radius: 12px;
}

QComboBox,
QSpinBox,
QLineEdit {
    padding: 0 14px;
    min-height: 46px;
    max-height: 46px;
}

QComboBox:hover,
QSpinBox:hover,
QLineEdit:hover,
QTableView:hover,
QListWidget:hover {
    border-color: #93c5fd;
}

QComboBox:focus,
QSpinBox:focus,
QLineEdit:focus,
QTableView:focus,
QListWidget:focus {
    border: 1px solid #60a5fa;
}

QComboBox::drop-down,
QSpinBox::up-button,
QSpinBox::down-button {
    border: none;
    width: 24px;
}

QHeaderView::section {
    background: #f8fafc;
    color: #374151;
    border: none;
    border-bottom: 1px solid #e5e7eb;
    padding: 10px 12px;
    font-weight: 600;
}

QTableView {
    gridline-color: #f3f4f6;
    selection-background-color: #dbeafe;
    selection-color: #111827;
    alternate-background-color: #f8fafc;
}

QListWidget {
    padding: 10px;
    outline: none;
}

QListWidget::item {
    background: white;
    color: #111827;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 4px 0;
    font-size: 15px;
}

QListWidget::item:alternate {
    background: #f8fafc;
}

QListWidget::item:selected {
    background: #dbeafe;
    color: #111827;
    border: 1px solid #93c5fd;
}

QListWidget::item:hover {
    background: #eff6ff;
    color: #111827;
}
"""
