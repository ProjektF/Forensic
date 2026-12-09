import os,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'qt_client'))
from secure_core_client import CoreClient
suffix='.exe' if os.name=='nt' else ''
exe=root/'core'/'target'/'release'/('atwi-secure-core'+suffix)
with tempfile.TemporaryDirectory() as tmp:
    os.environ['ATWI_DATA_DIR']=tmp
    client=CoreClient(exe)
    try:
        health=client.call('health')
        assert health['service']=='ATWI Secure Core'
        before=client.call('case.list')['cases']
        created=client.call('case.create',name='CI integration case')
        after=client.call('case.list')['cases']
        assert len(after)==len(before)+1
        assert any(item['id']==created['id'] for item in after)
        try:client.call('operation.unknown')
        except RuntimeError:pass
        else:raise AssertionError('Unknown operation accepted')
    finally:client.close()
print('Rust IPC integration passed')
