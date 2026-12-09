import json,socket,threading,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qt_client'))
from secure_core_client import CoreClient
class MockCoreTests(unittest.TestCase):
 def test_protocol(self):
  listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen(1)
  port=listener.getsockname()[1]
  def serve():
   conn,_=listener.accept()
   with conn:
    request=json.loads(conn.makefile('rb').readline())
    assert request['token']=='t'*64
    conn.sendall(json.dumps({'ok':True,'data':{'cases':[]},'error':None}).encode()+b'\n')
   listener.close()
  thread=threading.Thread(target=serve);thread.start()
  client=CoreClient.__new__(CoreClient);client.port=port;client.token='t'*64
  self.assertEqual(client.call('case.list'),{'cases':[]});thread.join()
if __name__=='__main__':unittest.main()
