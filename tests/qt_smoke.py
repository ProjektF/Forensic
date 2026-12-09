import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qt_client'))
from atwi_secure_qt import Window
class FakeCore:
    def call(self,operation,**kwargs):
        if operation=='case.list':return {'cases':[{'id':1,'name':'QA Test'}]}
        if operation=='case.create':return {'id':2,'name':kwargs['name']}
        raise AssertionError(operation)
app=QApplication([])
window=Window(FakeCore())
assert window.items.count()==1
assert 'QA Test' in window.items.item(0).text()
window.close()
print('Qt smoke passed')
