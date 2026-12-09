import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from release_gate import REQUIRED,evaluate
class ReleaseGateTests(unittest.TestCase):
 def test_missing_fails(self):self.assertEqual(evaluate({'checks':{}})['status'],'NO-GO')
 def test_all_with_evidence_pass(self):
  checks={name:{'status':'PASS','evidence':'reviewed://test-record'} for name in REQUIRED}
  self.assertEqual(evaluate({'checks':checks})['status'],'GO')
 def test_empty_evidence_fails(self):
  checks={name:{'status':'PASS','evidence':'record'} for name in REQUIRED}
  checks['penetration_test']['evidence']=''
  self.assertEqual(evaluate({'checks':checks})['status'],'NO-GO')
if __name__=='__main__':unittest.main()
