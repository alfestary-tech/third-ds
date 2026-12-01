import sqlite3
import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem,
)
from UI.add_edit_coffee_form_ui import Ui_AddEditCoffeeForm
from UI.main_ui import Ui_MainWindow


BASE_DIR = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "coffee.sqlite"


class AddEditCoffeeForm(QDialog, Ui_AddEditCoffeeForm):
    def __init__(self, coffee_id=None, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.coffee_id = coffee_id
        self.buttonBox.accepted.connect(self.save_coffee)
        self.buttonBox.rejected.connect(self.reject)

        if coffee_id is not None:
            self.setWindowTitle("Изменить кофе")
            with sqlite3.connect(DB_PATH) as connection:
                row = connection.execute(
                    "SELECT name, roast, form, taste, price, package_grams "
                    "FROM coffee WHERE id = ?", (coffee_id,)
                ).fetchone()
            if row is None:
                raise ValueError(f"Кофе с ID {coffee_id} не найден")
            name, roast, form, taste, price, package_grams = row
            self.nameEdit.setText(name)
            self.roastBox.setCurrentText(roast)
            self.formBox.setCurrentText(form)
            self.tasteEdit.setPlainText(taste)
            self.priceSpin.setValue(price)
            self.packageSpin.setValue(package_grams)

    def save_coffee(self):
        name = self.nameEdit.text().strip()
        taste = self.tasteEdit.toPlainText().strip()
        if not name or not taste:
            QMessageBox.warning(self, "Ошибка", "Укажите название и описание вкуса.")
            return

        values = (
            name,
            self.roastBox.currentText(),
            self.formBox.currentText(),
            taste,
            self.priceSpin.value(),
            self.packageSpin.value(),
        )
        with sqlite3.connect(DB_PATH) as connection:
            if self.coffee_id is None:
                connection.execute(
                    "INSERT INTO coffee (name, roast, form, taste, price, package_grams) "
                    "VALUES (?, ?, ?, ?, ?, ?)", values
                )
            else:
                connection.execute(
                    "UPDATE coffee SET name = ?, roast = ?, form = ?, taste = ?, "
                    "price = ?, package_grams = ? WHERE id = ?",
                    values + (self.coffee_id,),
                )
        self.accept()


class CoffeeWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.addButton.clicked.connect(self.add_coffee)
        self.editButton.clicked.connect(self.edit_coffee)
        self.load_coffee()

    def add_coffee(self):
        if AddEditCoffeeForm(parent=self).exec() == QDialog.DialogCode.Accepted:
            self.load_coffee()

    def edit_coffee(self):
        row = self.tableWidget.currentRow()
        if row < 0:
            QMessageBox.information(self, "Выберите кофе", "Сначала выберите строку в таблице.")
            return
        coffee_id = int(self.tableWidget.item(row, 0).text())
        if AddEditCoffeeForm(coffee_id, self).exec() == QDialog.DialogCode.Accepted:
            self.load_coffee()

    def load_coffee(self):
        with sqlite3.connect(DB_PATH) as connection:
            rows = connection.execute(
                "SELECT id, name, roast, form, taste, price, package_grams "
                "FROM coffee ORDER BY id"
            ).fetchall()

        self.tableWidget.setRowCount(len(rows))
        for row_number, row in enumerate(rows):
            for column_number, value in enumerate(row):
                self.tableWidget.setItem(
                    row_number, column_number, QTableWidgetItem(str(value))
                )
        self.tableWidget.resizeColumnsToContents()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CoffeeWindow()
    window.show()
    sys.exit(app.exec())
