import sys
import os
import shutil
import sqlite3
import subprocess
import platform

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

#db
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nim TEXT,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nim TEXT,
    nama_file TEXT,
    path TEXT
)
""")

conn.commit()

#login bang
class Login(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HMTI LOCKER")

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)

        title = QLabel("HMTI LOCKER")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #0F2573;")
        title.setAlignment(Qt.AlignCenter)

        self.nim = QLineEdit()
        self.nim.setPlaceholderText("NIM")

        self.pw = QLineEdit()
        self.pw.setPlaceholderText("Password")
        self.pw.setEchoMode(QLineEdit.Password)

        btn_login = QPushButton("Login")
        btn_register = QPushButton("Register")

        btn_login.clicked.connect(self.login)
        btn_register.clicked.connect(self.open_register)

        layout.addWidget(title)
        layout.addWidget(self.nim)
        layout.addWidget(self.pw)
        layout.addWidget(btn_login)
        layout.addWidget(btn_register) 

        self.setLayout(layout)

    def login(self):
        nim = self.nim.text()
        pw = self.pw.text()

        cursor.execute("SELECT * FROM user WHERE nim=? AND password=?", (nim, pw))
        user = cursor.fetchone()

        if user:
            self.locker = Locker(nim)
            self.locker.show()
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Hmm...Gagal Cuy")

    def open_register(self):
        self.reg = Register()
        self.reg.show()


# regis page
class Register(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Register")

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)

        title = QLabel("REGISTER")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0F2573;")

        self.nim = QLineEdit()
        self.nim.setPlaceholderText("NIM")

        self.pw = QLineEdit()
        self.pw.setPlaceholderText("Password")

        btn = QPushButton("Daftar")
        btn.clicked.connect(self.register)

        layout.addWidget(title)
        layout.addWidget(self.nim)
        layout.addWidget(self.pw)
        layout.addWidget(btn)

        self.setLayout(layout)

    def register(self):
        nim = self.nim.text()
        pw = self.pw.text()

        cursor.execute("INSERT INTO user (nim, password) VALUES (?, ?)", (nim, pw))
        conn.commit()

        os.makedirs(f"uploads/{nim}", exist_ok=True)

        QMessageBox.information(self, "Sukses", "User berhasil dibuat")
        self.close()


# loker page
class Locker(QWidget):
    def __init__(self, nim):
        super().__init__()
        self.nim = nim
        self.setWindowTitle(f"Locker - {nim}")

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(10)

        title = QLabel(f"Locker - {nim}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0F2573;")

        self.listWidget = QListWidget()
        self.load_files()

        btn_upload = QPushButton("Upload")
        btn_open = QPushButton("Open")
        btn_delete = QPushButton("Delete")

        btn_upload.clicked.connect(self.upload)
        btn_open.clicked.connect(self.open_file)
        btn_delete.clicked.connect(self.delete_file)

        layout.addWidget(title)
        layout.addWidget(self.listWidget)
        layout.addWidget(btn_upload)
        layout.addWidget(btn_open)
        layout.addWidget(btn_delete)

        self.setLayout(layout)

    def load_files(self):
        self.listWidget.clear()
        folder = f"uploads/{self.nim}"

        if os.path.exists(folder):
            for f in os.listdir(folder):
                self.listWidget.addItem(f)

    def upload(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Pilih File")

        if file_path:
            filename = os.path.basename(file_path)
            dest_folder = f"uploads/{self.nim}"
            os.makedirs(dest_folder, exist_ok=True)

            dest = os.path.join(dest_folder, filename)
            shutil.copy(file_path, dest)

            cursor.execute(
                "INSERT INTO files (nim, nama_file, path) VALUES (?, ?, ?)",
                (self.nim, filename, dest)
            )
            conn.commit()

            self.load_files()

    def open_file(self):
        item = self.listWidget.currentItem()
        if item:
            path = os.path.abspath(f"uploads/{self.nim}/{item.text()}")

            if not os.path.exists(path):
                QMessageBox.warning(self, "Error", "File tidak ditemukan")
                return

            try:
                if platform.system() == "Windows":
                    os.startfile(path)
                elif platform.system() == "Darwin":
                    subprocess.call(["open", path])
                else:
                    subprocess.call(["xdg-open", path])
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def delete_file(self):
        item = self.listWidget.currentItem()
        if item:
            path = f"uploads/{self.nim}/{item.text()}"

            if os.path.exists(path):
                os.remove(path)

            cursor.execute(
                "DELETE FROM files WHERE nim=? AND nama_file=?",
                (self.nim, item.text())
            )
            conn.commit()

            self.load_files()


# app
app = QApplication(sys.argv)

#style
app.setStyleSheet("""
QWidget {
    background-color: white;
    font-family: Segoe UI;
    font-size: 14px;
}

QLineEdit {
    border: 2px solid #0F2573;
    border-radius: 8px;
    padding: 6px;
}

QPushButton {
    background-color: #0F2573;
    color: white;
    border-radius: 8px;
    padding: 8px;
}

QPushButton:hover {
    background-color: #123a9c;
}

QListWidget {
    border: 2px solid #0F2573;
    border-radius: 8px;
}
""")

window = Login()
window.resize(300, 300)
window.show()

sys.exit(app.exec_())