"""Qt-to-Rust local authenticated transport. Does not access the case store directly."""
import json
import socket
import subprocess
from pathlib import Path

class CoreClient:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(Path(executable).resolve())],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
        try:
            startup=json.loads(self.process.stdout.readline())
            self.port=int(startup['port']);self.token=startup['token']
            if not (1<=self.port<=65535 and len(self.token)==64):raise ValueError('Invalid core startup')
        except Exception:
            self.close();raise
    def call(self,operation,**args):
        message=json.dumps({'token':self.token,'operation':operation,'args':args},ensure_ascii=False).encode()+b'\n'
        if len(message)>65536:raise ValueError('Request too large')
        with socket.create_connection(('127.0.0.1',self.port),timeout=5) as conn:
            conn.settimeout(10);conn.sendall(message)
            with conn.makefile('rb') as reader:
                response=reader.readline(65537)
        if not response or len(response)>65536:raise RuntimeError('Invalid core response')
        doc=json.loads(response)
        if not doc.get('ok'):raise RuntimeError(doc.get('error','Unknown core error'))
        return doc['data']
    def close(self):
        process=getattr(self,'process',None)
        if process and process.poll() is None:
            process.terminate()
            try:process.wait(timeout=3)
            except subprocess.TimeoutExpired:process.kill();process.wait()
