import sys
import requests
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from functools import partial

SERVER_URL = "http://127.0.0.1:8000"

class SearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Поиск ГОСТов")
        self.setFixedSize(600, 400)
        
        layout = QVBoxLayout(self)
        
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Например: гайка, болт...")
        self.btn_search = QPushButton("Искать")
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.btn_search)
        
        self.status_label = QLabel("Введите запрос")
        self.results_list = QListWidget()
        
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить ГОСТ")
        self.btn_cancel = QPushButton("Закрыть")
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(search_layout)
        layout.addWidget(self.status_label)
        layout.addWidget(self.results_list)
        layout.addLayout(btn_layout)
        
        self.btn_search.clicked.connect(self.search_gosts)
        self.btn_add.clicked.connect(self.add_gost)
        self.btn_cancel.clicked.connect(self.reject)
        self.results_list.itemDoubleClicked.connect(self.add_gost)
        
        self.gosts_data = []
    
    def search_gosts(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, "Ошибка", "Введите запрос")
            return
        
        self.status_label.setText("Ищем ГОСТы...")
        QApplication.processEvents()
        
        try:
            response = requests.get(f"{SERVER_URL}/search", params={"query": query})
            data = response.json()
            
            self.results_list.clear()
            self.gosts_data = data.get("gosts", []) 
            
            if data.get("error"):
                self.status_label.setText(f"Ошибка: {data['error']}")
            elif not self.gosts_data:
                self.status_label.setText("ГОСТы не найдены")
            else:
                self.status_label.setText(f"Найдено ГОСТов: {len(self.gosts_data)}")
            
            for gost in self.gosts_data:
                item_text = f"{gost['code']} - {gost['name'][:70]}..."
                item = QListWidgetItem(item_text)
                self.results_list.addItem(item)
                
        except Exception as e:
            self.status_label.setText("Ошибка соединения")
            QMessageBox.critical(self, "Ошибка", f"Ошибка поиска: {str(e)}")
    
    def add_gost(self):
        selected = self.results_list.currentItem()
        if not selected:
            QMessageBox.warning(self, "Ошибка", "Выберите ГОСТ")
            return
        
        index = self.results_list.currentRow()
        if 0 <= index < len(self.gosts_data):
            gost = self.gosts_data[index]
            
            try:
                gost_data = {
                    "code": gost['code'],
                    "name": gost['name'],
                    "url": gost['url']
                }
                
                response = requests.post(f"{SERVER_URL}/gosts/add", json=gost_data)
                if response.status_code == 200:
                    QMessageBox.information(self, "Успех", "ГОСТ добавлен!")
                    self.accept()
                else:
                    error_data = response.json()
                    error = error_data.get("detail", "Ошибка добавления")
                    QMessageBox.warning(self, "Ошибка", error)
                    
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")

class GostApp(QMainWindow):
    def __init__(self, parent = None):
        super().__init__(parent)
        self.setWindowTitle("Мои ГОСТы")
        self.setGeometry(100, 100, 900, 500)
        
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        btn_layout = QHBoxLayout()
        self.btn_refresh = QPushButton("Обновить список")
        self.btn_search = QPushButton("Найти ГОСТ")
        
        self.btn_refresh.clicked.connect(self.load_gosts)
        self.btn_search.clicked.connect(self.open_search)
        
        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_search)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Код ГОСТа", "Название", "Ссылка", "Удалить"])
        
        self.table.setColumnWidth(0, 150)
        self.table.setColumnWidth(1, 400)
        self.table.setColumnWidth(2, 200)
        self.table.setColumnWidth(3, 80)
        
        layout.addLayout(btn_layout)
        layout.addWidget(self.table)
        
        self.load_gosts()
    
    def load_gosts(self):
        try:
            response = requests.get(f"{SERVER_URL}/gosts")
            gosts = response.json()
            self.table.setRowCount(len(gosts))
            
            for row, gost in enumerate(gosts):
                self.table.setItem(row, 0, QTableWidgetItem(gost['code']))
                self.table.setItem(row, 1, QTableWidgetItem(gost['name']))
                
                if gost.get('url'):
                    link_item = QTableWidgetItem("Открыть")
                    link_item.setData(Qt.UserRole, gost['url'])
                    self.table.setItem(row, 2, link_item)
                else:
                    self.table.setItem(row, 2, QTableWidgetItem(""))
                
                btn_delete = QPushButton("Удалить")
                btn_delete.clicked.connect(partial(self.delete_gost, gost['id']))
                self.table.setCellWidget(row, 3, btn_delete)
            
            self.table.cellDoubleClicked.connect(self.open_link)
                
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки: {str(e)}")
    
    def open_link(self, row, column):
        if column == 2:
            item = self.table.item(row, column)
            if item and item.data(Qt.UserRole):
                url = item.data(Qt.UserRole)
                import webbrowser
                webbrowser.open(url)
    
    def open_search(self):
        dialog = SearchDialog(self)
        if dialog.exec():
            self.load_gosts()
    
    def delete_gost(self, gost_id):
        ok = QMessageBox.question(self, "Удалить", "Удалить этот ГОСТ из списка?", QMessageBox.Yes | QMessageBox.No)
        if ok == QMessageBox.Yes:
            try:
                response = requests.delete(f"{SERVER_URL}/gosts/{gost_id}")
                if response.status_code == 200:
                    self.load_gosts()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось удалить ГОСТ")
            except:
                QMessageBox.critical(self, "Ошибка", "Ошибка соединения")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GostApp()
    window.show()
    sys.exit(app.exec())