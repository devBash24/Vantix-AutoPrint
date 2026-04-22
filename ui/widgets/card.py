from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget


class Card(QFrame):
    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("card", True)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(15, 23, 42, 18))
        self.setGraphicsEffect(shadow)

        self.body_layout = QVBoxLayout(self)
        self.body_layout.setContentsMargins(20, 20, 20, 20)
        self.body_layout.setSpacing(14)
        self.body_layout.setSizeConstraint(QVBoxLayout.SizeConstraint.SetMinimumSize)

        title_label = QLabel(title)
        title_label.setProperty("role", "cardTitle")
        self.body_layout.addWidget(title_label)
        self.title_label = title_label

    def add_widget(self, widget: QWidget, stretch: int = 0) -> None:
        self.body_layout.addWidget(widget, stretch)

    def add_layout(self, layout: QVBoxLayout | QHBoxLayout, stretch: int = 0) -> None:
        self.body_layout.addLayout(layout, stretch)
