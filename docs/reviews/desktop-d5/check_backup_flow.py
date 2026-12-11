"""Exercise the installed backup and recovery RPCs with synthetic source records."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
from receiver.verify_received import rpc

HERE = Path(__file__).resolve().parent

def run(package, directory):
    sender, receiver = directory/'sender', directory/'receiver'
    sample = HERE/'receiver/example.cllot'
    original = json.loads(sample.read_bytes())['lots'][0]
    rpc(package,sender,'import_lot',path=str(sample))
    other = rpc(package,sender,'create',name='D5 backup test')['lot']['id']
    isolated = rpc(package,receiver,'create',name='Unrelated local record')['lot']['id']
    archive=directory/'library.clbackup'
    rpc(package,sender,'backup_library',path=str(archive))
    first=rpc(package,receiver,'restore_library',path=str(archive))
    assert first['inserted']==2 and first['skipped']==0
    second=rpc(package,receiver,'restore_library',path=str(archive))
    assert second['inserted']==0 and second['skipped']==2
    output=directory/'after.clbackup'
    rpc(package,receiver,'backup_library',path=str(output))
    before=output.read_bytes()
    recovered={lot['lot']['id']:lot for lot in json.loads(before)['lots']}
    assert set(recovered)=={other,isolated,original['lot']['id']}
    assert recovered[original['lot']['id']]==original
    collision=json.loads(archive.read_bytes())
    collision['lots'][0]['lot']['name']='Conflicting name'
    archive.write_text(json.dumps(collision),encoding='utf-8')
    try:
        rpc(package,receiver,'restore_library',path=str(archive))
    except ValueError:
        pass
    else:
        raise AssertionError('Conflicting archive accepted')
    rpc(package,receiver,'backup_library',path=str(output))
    assert output.read_bytes()==before
    archive.write_bytes(b'{"format":')
    try:
        rpc(package,receiver,'restore_library',path=str(archive))
    except ValueError:
        pass
    else:
        raise AssertionError('Truncated archive accepted')
    rpc(package,receiver,'backup_library',path=str(output))
    assert output.read_bytes()==before
    return dict(added=first['inserted'],skipped_on_repeat=second['skipped'],unrelated_survived=True,
                full_source_lot_and_history_equal=True,conflict_and_truncation_preserved_library=True)

if __name__=='__main__':
    package=Path(sys.argv[1])
    with TemporaryDirectory(dir=HERE.parents[2]/'.cvf/runtime',prefix='d5-recovery-test-') as tmp:
        result=run(package,Path(tmp))
    print(json.dumps(result,indent=2))
