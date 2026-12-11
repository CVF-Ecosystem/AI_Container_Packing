"""Check data and earlier installed programs around the D5 setup."""
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'desktop-d4'))
from check_upgrade import inventory, sha

def main(stage):
    now=inventory()
    d4=HERE.parents[2]/'release/desktop-d4/Container-Lab-Desktop-D4-Setup.exe'
    now['files'][d4.name]=sha(d4)
    baseline=HERE/'upgrade-before.json'
    if stage in ('before-final','installed-final'):
        baseline=HERE/'upgrade-before-final.json'
    if stage in ('before','before-final'):
        with baseline.open('x',encoding='utf-8') as f:
            json.dump(now,f,indent=2)
        return
    before=json.loads(baseline.read_bytes())
    assert now['files']==before['files'] and before['programs'].items()<=now['programs'].items()
    assert now['schema']==before['schema']==1
    for table,rows in before['records'].items():
        assert rows.items()<=now['records'][table].items()
        if stage in ('installed','installed-final'):
            assert rows==now['records'][table]
    output={'stage':stage,'all_prior_records_unchanged':{k:len(v) for k,v in before['records'].items()},
            'schema':now['schema'],'earlier_programs':len(before['programs']),'earlier_release_files':now['files']}
    (HERE/f'upgrade-{stage}.json').write_text(json.dumps(output,indent=2),encoding='utf-8')

if __name__=='__main__':
    main(sys.argv[1])
