"""Reproduce the optional coverage regression from two preserved exact ZIP files."""

import json,sys
from pathlib import Path
import uuid
root=Path.cwd()
sys.path.insert(0,str(root/'docs/reviews/required-candidate-repair'))
import independent_runtime as qa
portable=qa.PORTABLE
old=Path(sys.argv[1]).resolve()
new=Path(sys.argv[2]).resolve()
hashes={'old':'9e572536a037eb8cd2c8b667a8bb61d27aeb6d762d7ed3c8159507452bf40a85',
        'bonus':'1673f833eb1dce07361330670ba0b38e9e4897bbe19cff754e3f6a6ba3cc95e7'}
rows=[qa.row('REQ',(100,100,100),required=True),qa.row('LARGE',(650,350,260),mass='2.000'),
      qa.row('SMALL',(120,110,100),qty=2)]
evidence={}
for label,path in [('old',old),('bonus',new)]:
 assert qa.sha(path.read_bytes())==hashes[label]
 portable['extract'].__globals__['ZIP']=path
 install=portable['RUNTIME']/('So ca khong gian '+uuid.uuid4().hex[:8])
 portable['extract'](install)
 launch={}
 with portable['launch'](install,launch) as port:
  for index,items in enumerate([rows,[rows[0],rows[2],rows[1]]]):
   entry=evidence.setdefault(f'order{index+1}',{})
   request=dict(preset='20DC',payload='3.000',cargo=items,goal_mode='BEST_FEASIBLE_PARTIAL')
   result=qa.solve(port,request)
   bundle,raw=qa.source_bundle(port,result)
   attempts=bundle['search_attempts']
   assert len(attempts)==1 and len(attempts[0]['observed_candidates'])==1
   entry[label]={'archive_sha256':hashes[label],'run_id':result['run_id'],'source_job_hash':bundle['job']['job_hash'],
    'required':bundle['job']['cargo_units'][0]['uid'],'placed':sorted(x['uid'] for x in bundle['plan']['placements']),
    'snapshot_sha256':qa.sha(raw), 'plan_hash':bundle['plan']['plan_hash'],'native_certificate':bundle['native_certificate'],
    'native_result':bundle['native_result'],'expected_check_count':len(bundle['plan']['checks']),
    'native_options':bundle['solver_options'], 'seconds':attempts[0]['seconds']}
 for entry in evidence.values():
  entry[label]['launcher']=launch
for entry in evidence.values():
 assert entry['old']['source_job_hash']==entry['bonus']['source_job_hash']
 assert len(entry['old']['placed'])==3 and len(entry['bonus']['placed'])==2
print(json.dumps(evidence,indent=2),flush=True)
