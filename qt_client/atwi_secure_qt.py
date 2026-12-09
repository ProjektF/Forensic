"""Minimal Qt UI driven solely through the Rust local API."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QListWidget,QInputDialog,QMessageBox
from secure_core_client import CoreClient

class Window(QMainWindow):
    def __init__(self,core):
        super().__init__();self.core=core;self.setWindowTitle('ATWI Forensics | Secure Core Preview');self.resize(750,520)
        self.setStyleSheet('QWidget{background:#102333;color:#e6f5fa;font-size:14px} QPushButton{background:#13677b;padding:10px;border-radius:6px} QListWidget{background:#19384a}')
        root=QWidget();self.setCentralWidget(root);layout=QVBoxLayout(root)
        title=QLabel('ATWI FORENSICS | SECURE CORE');title.setStyleSheet('font-size:23px;color:#40d5e3;font-weight:bold');layout.addWidget(title)
        layout.addWidget(QLabel('Rust-Dienst über authentifizierte lokale Schnittstelle. Entwicklungsprototyp.'))
        bar=QHBoxLayout();layout.addLayout(bar)
        for label,fn in [('Fälle aktualisieren',self.refresh),('Fall anlegen',self.create)]:
            button=QPushButton(label);button.clicked.connect(fn);bar.addWidget(button)
        self.items=QListWidget();layout.addWidget(self.items)
        self.refresh()
    def refresh(self):
        try:
            self.items.clear()
            for item in self.core.call('case.list')['cases']:
                self.items.addItem(f"{item['id']} | {item['name']}")
        except Exception as exc:QMessageBox.warning(self,'Secure Core',str(exc))
    def create(self):
        name,ok=QInputDialog.getText(self,'Fall erstellen','Fallname:')
        if ok and name.strip():
            try:self.core.call('case.create',name=name);self.refresh()
            except Exception as exc:QMessageBox.warning(self,'Secure Core',str(exc))

def main():
    if len(sys.argv)!=2:raise SystemExit('Usage: python atwi_secure_qt.py /path/to/atwi-secure-core')
    app=QApplication(sys.argv)
    core=CoreClient(sys.argv[1])
    try:
        window=Window(core);window.show();return app.exec()
    finally:core.close()
if __name__=='__main__':sys.exit(main())
