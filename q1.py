import sys
import os
import subprocess
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QLineEdit, QLabel, QFileDialog, QMessageBox
)
from PySide6.QtGui import QIntValidator


class GradesApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Grades Correction Tool")
        self.resize(650, 580)

        self.student_ids = []
        self.original_grades = []
        self.corrected_grades = []
        self.selected_file = ''

        self.init_ui()
        self.load_stylesheet()

    def init_ui(self):
        layout = QVBoxLayout()

        top_bar = QHBoxLayout()
        self.load_btn = QPushButton("Load Grades File")
        self.load_btn.clicked.connect(self.load_file)

        self.about_btn = QPushButton("About")
        self.about_btn.clicked.connect(self.show_about)

        top_bar.addWidget(self.load_btn)
        top_bar.addStretch()
        top_bar.addWidget(self.about_btn)
        layout.addLayout(top_bar)

        self.table = QTableWidget(50, 3)
        self.table.setHorizontalHeaderLabels(["ID", "Original Grades", "Corrected Grades"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        self.avg_label = QLabel("Original Average: -  |  Corrected Average: -")
        layout.addWidget(self.avg_label)

        bottom_bar = QHBoxLayout()
        bonus_label = QLabel("Bonus Points (Press Enter):")
        self.bonus_input = QLineEdit()
        self.bonus_input.setValidator(QIntValidator(-100, 100))
        self.bonus_input.setPlaceholderText("Enter integer...")
        self.bonus_input.setEnabled(False)
        self.bonus_input.returnPressed.connect(self.apply_bonus)

        self.update_btn = QPushButton("Update File")
        self.update_btn.setEnabled(False)
        self.update_btn.clicked.connect(self.update_file)

        bottom_bar.addWidget(bonus_label)
        bottom_bar.addWidget(self.bonus_input)
        bottom_bar.addWidget(self.update_btn)
        layout.addLayout(bottom_bar)

        self.setLayout(layout)

    def load_stylesheet(self):
        qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

    def update_table(self):
        self.table.setRowCount(len(self.student_ids))
        for i in range(len(self.student_ids)):
            self.table.setItem(i, 0, QTableWidgetItem(str(self.student_ids[i])))
            self.table.setItem(i, 1, QTableWidgetItem(str(self.original_grades[i])))
            self.table.setItem(i, 2, QTableWidgetItem(str(self.corrected_grades[i])))
        self.update_averages()

    def update_averages(self):
        if not self.original_grades:
            self.avg_label.setText("Original Average: -  |  Corrected Average: -")
            return
        orig_avg = sum(self.original_grades) / len(self.original_grades)
        corr_avg = sum(self.corrected_grades) / len(self.corrected_grades)
        self.avg_label.setText(
            f"Original Average: {orig_avg:.2f}  |  Corrected Average: {corr_avg:.2f}"
        )

    def show_about(self):
        QMessageBox.about(
            self,
            "About",
            "Grades Correction Tool\n"
            "Created by: Oren Sela\n"
            "GitHub: https://github.com/orensela/Q1_Grades"
        )

    def open_file_externally(self, file_path):
        if sys.platform == "win32":
            os.startfile(file_path)
        elif sys.platform == "darwin":
            subprocess.call(["open", file_path])
        else:
            subprocess.call(["xdg-open", file_path])

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Grades File", "", "CSV Files (*.csv)"
        )
        if not file_path:
            return

        self.selected_file = file_path
        self.student_ids = []
        self.original_grades = []
        self.corrected_grades = []

        with open(self.selected_file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in lines[1:]:
            line = line.strip()
            if line:
                parts = line.split(",")
                student_id = parts[0].strip()
                grade = int(parts[1].strip())
                self.student_ids.append(student_id)
                self.original_grades.append(grade)
                self.corrected_grades.append(grade)

        self.bonus_input.setEnabled(True)
        self.update_btn.setEnabled(True)
        self.update_table()

    def apply_bonus(self):
        text = self.bonus_input.text().strip()
        if not text:
            return

        bonus = int(text)
        for i in range(len(self.original_grades)):
            new_grade = self.original_grades[i] + bonus
            if new_grade > 100:
                new_grade = 100
            elif new_grade < 0:
                new_grade = 0
            self.corrected_grades[i] = new_grade

        self.update_table()

    def update_file(self):
        if not self.selected_file:
            return

        with open(self.selected_file, "w", encoding="utf-8") as f:
            f.write("ID,Grade\n")
            for i in range(len(self.student_ids)):
                f.write(f"{self.student_ids[i]},{self.corrected_grades[i]}\n")

        self.open_file_externally(self.selected_file)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GradesApp()
    window.show()
    sys.exit(app.exec())