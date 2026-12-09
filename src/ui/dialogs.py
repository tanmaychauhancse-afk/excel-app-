from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QFormLayout, QSpinBox, QLineEdit, QPushButton
from src.config import MAX_SPINBOX_ROWS


class NewTableDialog(QDialog):
    def __init__(self, parent=None, default_cols: str = ""):
        super().__init__(parent)
        self.setWindowTitle("New Data frame")
        self.setMinimumHeight(132)
        self.setMinimumWidth(320)

        layout = QFormLayout(self)
        layout.setFormAlignment(Qt.AlignmentFlag.AlignCenter)

        self.colnames_input = QLineEdit()
        self.colnames_input.setPlaceholderText("Enter column names separated by commas (e.g. ID, Score, Status)")
        if default_cols:
            self.colnames_input.setText(default_cols)

        self.rows_input = QSpinBox()
        self.rows_input.setRange(1, MAX_SPINBOX_ROWS)
        self.rows_input.setValue(10)

        self.submit_btn = QPushButton("Create Dataframe")
        self.submit_btn.setMaximumWidth(130)
        self.submit_btn.clicked.connect(self.accept)

        layout.addRow("Columns:", self.colnames_input)
        layout.addRow("Rows:", self.rows_input)
        layout.addRow(self.submit_btn)

    def get_values(self) -> tuple[int, list[str]]:
        rows = self.rows_input.value()
        raw_colnames = self.colnames_input.text().strip()
        col_names = [name.strip() for name in raw_colnames.split(",") if name.strip()]
        return rows, col_names