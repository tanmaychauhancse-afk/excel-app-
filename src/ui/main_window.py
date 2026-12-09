import re
import pandas as pd
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QShortcut, QKeySequence
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QGroupBox, QLabel, QLineEdit, QPushButton, QSpinBox, QComboBox,
    QCheckBox, QTableWidget, QTableWidgetItem, QSplitter, QStatusBar,
    QMessageBox, QFileDialog
)

from src.config import APP_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, MAX_SPINBOX_ROWS, SPLITTER_SIZES
from src.core.engine import BackendEngine
from src.core.history import HistoryManager
from src.io.file_handler import save_dataset, load_dataset
from src.ui.dialogs import NewTableDialog
from src.utils.parsers import parse_range_input


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.engine = BackendEngine()
        self.history = HistoryManager()
        self.current_df: pd.DataFrame | None = None

        self._setup_shortcuts()
        self._setup_ui()
        self._connect_signals()

    def _setup_shortcuts(self):
        self.undo_shortcut = QShortcut(QKeySequence("Ctrl+Z"), self)
        self.redo_shortcut = QShortcut(QKeySequence("Ctrl+Y"), self)

    def _setup_ui(self):
        self.col_select = QComboBox()
        self.col_select.setPlaceholderText("Select a column")

        self.range_input = QLineEdit()
        self.range_input.setPlaceholderText("eg: 5-10 or 0,10,2")
        self.range_btn = QPushButton("Apply Range")
        self.range_btn.setMaximumWidth(100)

        self.range_tag = QLineEdit()
        self.range_tag.setPlaceholderText("eg: ID,User")

        self.add_col_input = QLineEdit()
        self.add_col_input.setPlaceholderText("Columns to add")
        self.add_col_btn = QPushButton("Add Columns")
        self.add_col_btn.setMaximumWidth(100)

        self.remove_col_btn = QPushButton("Remove column")
        self.remove_col_btn.setMaximumWidth(170)

        self.clear_col_btn = QPushButton("Clear column")
        self.clear_col_btn.setMaximumWidth(170)

        self.update_col_input = QLineEdit()
        self.update_col_input.setPlaceholderText("New name")
        self.update_col_btn = QPushButton("Update")
        self.update_col_btn.setMaximumWidth(100)

        self.add_rows = QSpinBox()
        self.add_rows.setRange(1, MAX_SPINBOX_ROWS)
        self.add_rows.setMaximumWidth(150)

        self.add_rows_btn = QPushButton("Add Rows")
        self.add_rows_btn.setMaximumWidth(100)

        self.undo_btn = QPushButton("Undo")
        self.undo_btn.setMaximumWidth(100)

        self.redo_btn = QPushButton("Redo")
        self.redo_btn.setMaximumWidth(100)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(splitter)

        sidebar = QWidget()
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        table_menu = QGroupBox("Table Configuration")
        table_menu.setMaximumHeight(260)
        table_form = QGridLayout(table_menu)
        table_form.setAlignment(Qt.AlignmentFlag.AlignRight)

        table_form.addWidget(self.col_select, 0, 0)
        table_form.addWidget(self.clear_col_btn, 0, 1)
        table_form.addWidget(self.remove_col_btn, 0, 2)

        table_form.addWidget(QLabel("Enter an array input : "), 2, 0)
        table_form.addWidget(self.range_input, 2, 1)

        table_form.addWidget(QLabel("Give the array a Tag : "), 3, 0)
        table_form.addWidget(self.range_tag, 3, 1)
        table_form.addWidget(self.range_btn, 3, 2)

        table_form.addWidget(QLabel("Rename the column:"), 4, 0)
        table_form.addWidget(self.update_col_input, 4, 1)
        table_form.addWidget(self.update_col_btn, 4, 2)

        table_form.addWidget(QLabel("Add New Columns:"), 5, 0)
        table_form.addWidget(self.add_col_input, 5, 1)
        table_form.addWidget(self.add_col_btn, 5, 2)

        table_form.addWidget(QLabel("Add more rows:"), 6, 0)
        table_form.addWidget(self.add_rows, 6, 1)
        table_form.addWidget(self.add_rows_btn, 6, 2)

        table_form.addWidget(self.undo_btn, 7, 0)
        table_form.addWidget(self.redo_btn, 7, 1)

        self.new_tbl_btn = QPushButton("New Table")
        self.open_file_btn = QPushButton("Open Dataframe")
        self.save_btn = QPushButton("Save")
        self.save_btn.setMaximumWidth(150)

        layout.addWidget(table_menu)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.new_tbl_btn)
        button_layout.addWidget(self.open_file_btn)
        button_layout.addWidget(self.save_btn)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        button_layout.setSpacing(5)

        self.show_rows_checkbox = QCheckBox("Show row Numbers")
        self.result_label = QLabel("Result label waiting for input....")

        layout.addLayout(button_layout)
        layout.addWidget(self.result_label)
        layout.addWidget(self.show_rows_checkbox)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(12, 12, 12, 12)

        container_header = QLabel("Excel Preview")
        container_header.setStyleSheet("font-size: 16px; font-weight: bold; color: #333;")
        container_layout.addWidget(container_header)

        self.table_preview = QTableWidget()
        self.table_preview.setAlternatingRowColors(True)
        self.table_preview.setStyleSheet("""
            QTableWidget::item { padding-left: 12px; padding-right: 12px; }
            QTableWidget { alternate-background-color: #f2f2f2; background-color: #ffffff; }
        """)
        container_layout.addWidget(self.table_preview)

        self.setStatusBar(QStatusBar(self))
        self.show_rows_checkbox.setChecked(False)
        self.table_preview.verticalHeader().setVisible(False)

        splitter.addWidget(sidebar)
        splitter.addWidget(container)
        splitter.setSizes(SPLITTER_SIZES)

    def _connect_signals(self):
        self.show_rows_checkbox.toggled.connect(self.table_preview.verticalHeader().setVisible)
        self.new_tbl_btn.clicked.connect(self.new_dataframe)
        self.range_btn.clicked.connect(self.handle_apply_range)
        self.save_btn.clicked.connect(self.handle_save)
        self.add_col_btn.clicked.connect(self.handle_add_column)
        self.remove_col_btn.clicked.connect(self.handle_remove_column)
        self.clear_col_btn.clicked.connect(self.handle_clear_col)
        self.update_col_btn.clicked.connect(self.handle_rename_col)
        self.add_rows_btn.clicked.connect(self.handle_add_rows)
        self.table_preview.itemChanged.connect(self.written_by_user)
        self.undo_shortcut.activated.connect(self.handle_undo)
        self.undo_btn.clicked.connect(self.handle_undo)
        self.redo_shortcut.activated.connect(self.handle_redo)
        self.redo_btn.clicked.connect(self.handle_redo)
        self.open_file_btn.clicked.connect(self.handle_open)

    def handle_undo(self):
        try:
            self.current_df = self.history.undo(self.current_df)
            self.ui_reset()
            self.result_label.setText("<font color='blue'>Undone last action</font>")
        except ValueError as e:
            QMessageBox.warning(self, "Error", str(e))

    def handle_redo(self):
        try:
            self.current_df = self.history.redo(self.current_df)
            self.ui_reset()
            self.result_label.setText("<font color='blue'>Redone last action</font>")
        except ValueError as e:
            QMessageBox.warning(self, "Error", str(e))

    def ui_reset(self):
        self.render_table(self.current_df)
        if self.current_df is None:
            self.col_select.clear()
            self.table_preview.clear()
            self.table_preview.setRowCount(0)
            self.table_preview.setColumnCount(0)
            return
        self.col_select.blockSignals(True)
        self.col_select.clear()
        self.col_select.addItems(list(self.current_df.columns))
        self.col_select.blockSignals(False)

    def new_dataframe(self):
        existing_cols = ",".join(self.current_df.columns) if self.current_df is not None else ""
        dialog = NewTableDialog(self, default_cols=existing_cols)
        if dialog.exec():
            rows, col_names = dialog.get_values()
            if not col_names:
                self.result_label.setText("<font color='red'>Please fill out Column Names!</font>")
                return
            self.history.save_state(self.current_df)
            self.current_df = self.engine.create_table(rows, col_names)
            self.result_label.setText(f"<font color='green'>Successfully generated {rows}x{len(col_names)} dataset!</font>")
            self.ui_reset()

    def handle_data_safety(self) -> bool:
        col = self.col_select.currentText().strip()
        if self.current_df is None or col not in self.current_df.columns:
            return True
        has_data = self.current_df[col].dropna().astype(str).str.strip().ne("").any()
        if not has_data:
            return True
        reply = QMessageBox.question(
            self, "Warning", "The column data will be lost! Are you sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        return reply == QMessageBox.StandardButton.Yes

    def handle_apply_range(self):
        if self.current_df is None:
            QMessageBox.warning(self, "Error", "No dataset was loaded to be processed!")
            return
        col = self.col_select.currentText().strip()
        tag = self.range_tag.text().strip()
        if not col:
            QMessageBox.warning(self, "Error", "Please select a column first!")
            return
        try:
            arr_data = parse_range_input(self.range_input.text())
        except ValueError as e:
            QMessageBox.warning(self, "Error", str(e))
            return

        if not self.handle_data_safety():
            return

        try:
            self.history.save_state(self.current_df)
            self.current_df = self.engine.inject_array(df=self.current_df, col=col, arr_data=arr_data, tag=tag)
            self.result_label.setText("<font color='green'>Applied array to the column</font>")
            self.ui_reset()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def handle_add_column(self):
        if self.current_df is None:
            QMessageBox.warning(self, "Error", "No dataset was loaded to be processed!")
            return
        col = re.sub(r"(?<=\d)\s*-\s*", ",", self.add_col_input.text().strip())
        if not col:
            self.result_label.setText("<font color='black'>No input detected...</font>")
            return
        try:
            self.history.save_state(self.current_df)
            self.current_df = self.engine.add_column(self.current_df, col)
            self.add_col_input.clear()
            self.ui_reset()
            self.result_label.setText(f"<font color='green'>Added column {col}!</font>")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def handle_remove_column(self):
        if self.current_df is None:
            QMessageBox.critical(self, "Error", "No dataset was loaded to be processed!")
            return
        col = self.col_select.currentText().strip()
        if not col:
            QMessageBox.warning(self, "Error", "Please select a column first!")
            return
        if not self.handle_data_safety():
            return
        if col in self.current_df.columns:
            self.history.save_state(self.current_df)
            self.current_df = self.engine.remove_column(self.current_df, col)
            self.result_label.setText(f"<font color='green'>Removed column {col}!</font>")
            self.ui_reset()

    def handle_clear_col(self):
        if self.current_df is None:
            QMessageBox.warning(self, "Error", "No dataset was loaded to be processed!")
            return
        col = self.col_select.currentText().strip()
        if not col:
            QMessageBox.warning(self, "Error", "Please select a column first!")
            return
        if not self.handle_data_safety():
            return
        if col in self.current_df.columns:
            self.history.save_state(self.current_df)
            self.current_df = self.engine.clear_column(self.current_df, col)
            self.result_label.setText(f"<font color='green'>Cleared column {col}!</font>")
            self.ui_reset()

    def handle_rename_col(self):
        if self.current_df is None:
            QMessageBox.warning(self, "Error", "No dataset was loaded to be processed!")
            return
        old_col = self.col_select.currentText().strip()
        new_col = self.update_col_input.text().strip()
        if not old_col:
            QMessageBox.warning(self, "Error", "Please select a column first!")
            return
        if not new_col:
            QMessageBox.warning(self, "Error", "Please don't leave the Update Input blank!")
            return
        try:
            self.history.save_state(self.current_df)
            self.current_df = self.engine.rename_column(self.current_df, old_col, new_col)
            self.update_col_input.clear()
            self.result_label.setText(f"<font color='green'>Renamed {old_col} to {new_col}!</font>")
            self.ui_reset()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def handle_add_rows(self):
        if self.current_df is None:
            QMessageBox.warning(self, "Error", "No dataset was loaded to be processed!")
            return
        rows_val = self.add_rows.value()
        try:
            self.history.save_state(self.current_df)
            self.current_df = self.engine.add_row(self.current_df, rows_val)
            self.render_table(self.current_df)
            self.result_label.setText(f"<font color='green'>Added {rows_val} rows!</font>")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def written_by_user(self, item: QTableWidgetItem):
        if self.current_df is None:
            return
        self.history.save_state(self.current_df)
        self.current_df.iat[item.row(), item.column()] = item.text()
        self.table_preview.resizeColumnsToContents()

    def render_table(self, df: pd.DataFrame | None):
        if df is None or not isinstance(df, pd.DataFrame):
            self.table_preview.clear()
            self.table_preview.setRowCount(0)
            self.table_preview.setColumnCount(0)
            return
        self.table_preview.blockSignals(True)
        display_df = df.fillna("")
        rows, cols = display_df.shape
        self.table_preview.setRowCount(rows)
        self.table_preview.setColumnCount(cols)
        self.table_preview.setHorizontalHeaderLabels([str(col) for col in display_df.columns])
        for row_idx in range(rows):
            for col_idx in range(cols):
                val = str(display_df.iat[row_idx, col_idx])
                self.table_preview.setItem(row_idx, col_idx, QTableWidgetItem(val))
        self.table_preview.resizeColumnsToContents()
        self.table_preview.blockSignals(False)

    def handle_save(self):
        if self.current_df is None:
            QMessageBox.warning(self, "No Data", "Please generate a dataset first before saving!")
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Dataset", "", "Excel Files (*.xlsx);;CSV Files (*.csv);;PDF Files (*.pdf)"
        )
        if not file_path:
            return
        try:
            saved_path = save_dataset(self.current_df, file_path)
            QMessageBox.information(self, "Success", f"File saved successfully to: {saved_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save file: {e}")

    def handle_open(self):
        file_filter = "Excel Files (*.xlsx);;CSV Files (*.csv);;PDF Files (*.pdf)"
        file_path, _ = QFileDialog.getOpenFileName(self, "Open File", "", file_filter)
        if not file_path:
            return
        try:
            self.history.save_state(self.current_df)
            self.current_df = load_dataset(file_path)
            self.render_table(self.current_df)
            self.ui_reset()
            self.result_label.setText("<font color='green'>File loaded successfully!</font>")
        except Exception as e:
            QMessageBox.critical(self, "Error loading File!", f"File could not be opened! {e}")