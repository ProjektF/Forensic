#!/usr/bin/env python3
"""Fail-closed release evidence gate; requires independent review attestations."""
import argparse,hashlib,json,sys
from datetime import datetime,timezone
from pathlib import Path
REQUIRED=('windows_ci','linux_ci','security_scan','sbom_review','windows_signing','linux_signing','windows11_manual','linux_manual','penetration_test','forensic_validation','legal_review')
def evaluate(document, stage='final'):
    checks=document.get('checks',{})
    required=tuple(name for name in REQUIRED if stage=='final' or name not in ('windows_signing','linux_signing'))
    missing=[name for name in required if checks.get(name,{}).get('status')!='PASS' or not checks.get(name,{}).get('evidence')]
    return {'status':'GO' if not missing else 'NO-GO','missing_or_unverified':missing,'required':list(required)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',default='release-decision.json');p.add_argument('--stage',choices=['pre-sign','final'],default='final');a=p.parse_args()
    data=json.loads(Path(a.evidence).read_text(encoding='utf-8'))
    result=evaluate(data,a.stage);result['evaluated_utc']=datetime.now(timezone.utc).isoformat()
    Path(a.output).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    return 0 if result['status']=='GO' else 1
if __name__=='__main__':sys.exit(main())
