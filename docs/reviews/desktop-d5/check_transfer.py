"""Verify D5 transfer, refusal and recovery against the exact installed worker."""

from contextlib import closing
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from uuid import uuid4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INSTALL = json.loads((HERE / 'installation.json').read_bytes())
APP = Path(INSTALL['exe'])
RUNTIME = APP.parent / 'runtime/python/python.exe'
ENTRY = APP.parent / 'desktop/d2/transfer.py'
BASE = [str(RUNTIME), '-E', '-s', '-B']
SOURCE = HERE / 'receiver/example.cllot'


def rpc(data, action, *, ok=True, **args):
    req = {'action': action, 'args': {key: str(value) if isinstance(value, Path) else value
                                     for key, value in args.items()}}
    run = subprocess.run([*BASE, str(ENTRY), '--rpc', str(data)], cwd=ROOT,
                         input=json.dumps(req).encode(), capture_output=True, timeout=180, check=True)
    response = json.loads(run.stdout)
    assert response['ok'] is ok, (action, args, response)
    return response


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def state(data):
    with closing(sqlite3.connect((data / 'library.sqlite3').as_uri() + '?mode=ro', uri=True)) as db:
        return {
            'user_version': db.execute('PRAGMA user_version').fetchone()[0],
            'lots': db.execute('SELECT * FROM lots ORDER BY id').fetchall(),
            'inputs': db.execute('SELECT * FROM input_versions ORDER BY lot_id, version').fetchall(),
            'runs': db.execute('SELECT * FROM runs ORDER BY sequence').fetchall(),
        }


def write(path, content):
    path.write_text(json.dumps(content, ensure_ascii=False), encoding='utf-8')


# The child runs the unchanged installed implementation and pauses after the
# actual temp flush or first transaction insert. The parent kills the process.
PAUSED_CHILD = """
import importlib
import os
from pathlib import Path
import sys
import time

entry, action, db, target, marker = sys.argv[1:]
sys.path.insert(0, str(Path(entry).parent))
transfer = importlib.import_module('transfer')

def pause():
    Path(marker).write_text('ready', encoding='utf-8')
    time.sleep(120)

if action == 'backup_library':
    original = os.fsync
    def after_flush(fd):
        original(fd)
        pause()
    os.fsync = after_flush
else:
    original = transfer.add_lot
    def after_insert(store, snapshot):
        original(store, snapshot)
        pause()
    transfer.add_lot = after_insert

transfer.dispatch(Path(db), action, {'path': target})
"""


def interrupt(action, data, target, marker):
    process = subprocess.Popen([*BASE, '-c', PAUSED_CHILD, str(ENTRY), action,
                                str(data), str(target), str(marker)], cwd=ROOT,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 20
        while not marker.exists() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(0.05)
        assert marker.exists(), ('Child did not enter interruption window',
                                 process.communicate(timeout=1) if process.poll() is not None else action)
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=10)
    assert process.returncode != 0
    return process.returncode


def validate_rejections(directory, receiver, package, source, history):
    invalid = directory / 'invalid.cllot'
    refusal = {}
    candidates = {
        'truncated': source.read_bytes()[:-35],
        'invalid_utf8': b'\xff\xfe\xc3',
        'duplicate_key': b'{"format":"container-lab-lot","version":1,"version":9,"lots":[]}',
        'deep_tree': b'{"format":"container-lab-lot","version":1,"lots":' + b'[' * 96 + b']' * 96 + b'}',
        'nonfinite': b'{"format":"container-lab-lot","version":1,"lots":[{"lot":NaN}]}',
    }
    for key, data in candidates.items():
        invalid.write_bytes(data)
        refusal[key] = rpc(receiver, 'import_lot', path=invalid, ok=False)['error']

    versions = deepcopy(package)
    versions['version'] = 99
    wrong_kind = deepcopy(package)
    wrong_kind['format'] = 'container-lab-library'
    invalid_flag = deepcopy(package)
    invalid_flag['lots'][0]['runs'][0]['ok'] = 1
    invalid_draft = deepcopy(package)
    invalid_draft['lots'][0]['lot']['draft_version'] = 999
    wrong_input = deepcopy(package)
    wrong_input['lots'][0]['runs'][0]['input_version'] = 900
    wrong_run = deepcopy(package)
    wrong_run['lots'][0]['runs'][0]['result']['bundle']['run']['job_ref']['job_revision'] = True
    wrong_plan = deepcopy(package)
    wrong_plan['lots'][0]['runs'][0]['result']['bundle']['plan']['source']['run_id'] = 'different'
    duplicate_run = deepcopy(package)
    duplicate_run['lots'][0]['runs'].append(duplicate_run['lots'][0]['runs'][0])
    invalid_number = deepcopy(package)
    invalid_number['lots'][0]['lot']['revision'] = 2**64
    fake_plan = deepcopy(history)
    failed = next(run for lot in fake_plan['lots'] for run in lot['runs'] if not run['ok'])
    failed['result']['plan'] = package['lots'][0]['runs'][0]['result']['bundle']['plan']
    invalid_backup = directory / 'invalid.clbackup'
    write(invalid_backup, fake_plan)
    refusal['failed_outcome_with_visible_plan'] = rpc(receiver, 'restore_library', path=invalid_backup,
                                                     ok=False)['error']
    for name, case in (
        ('version', versions), ('wrong_kind', wrong_kind), ('boolean_type', invalid_flag),
        ('draft_link', invalid_draft), ('run_input_link', wrong_input), ('run_job_link', wrong_run),
        ('plan_run_link', wrong_plan), ('duplicate_run', duplicate_run), ('integer_range', invalid_number),
    ):
        write(invalid, case)
        refusal[name] = rpc(receiver, 'import_lot', path=invalid, ok=False)['error']

    with invalid.open('wb') as file:
        file.truncate((64 << 20) + 1)
    refusal['over_64_mib'] = rpc(receiver, 'import_lot', path=invalid, ok=False)['error']
    return refusal


def main():
    assert digest(APP) == INSTALL['exeSha256']
    folder = ROOT / 'release/desktop-d5'
    assert digest(folder / 'Container-Lab-Desktop-D5-Setup.exe') == INSTALL['setupSha256']
    source_package = json.loads(SOURCE.read_bytes())
    id_ = source_package['lots'][0]['lot']['id']
    with TemporaryDirectory(dir=HERE, prefix='.transfer-') as scratch:
        scratch = Path(scratch)
        sender, receiver, clean, restored = (scratch / name for name in ('sender', 'receiver', 'clean', 'restored'))
        lot_path, backup_path = scratch / 'portable.cllot', scratch / 'library.clbackup'
        assert rpc(sender, 'import_lot', path=SOURCE)['inserted'] == 1
        assert rpc(sender, 'export_lot', id=id_, path=lot_path)['lots'] == 1
        assert lot_path.read_bytes() == SOURCE.read_bytes()
        assert rpc(receiver, 'import_lot', path=lot_path)['inserted'] == 1
        snapshot = state(receiver)
        assert rpc(receiver, 'import_lot', path=lot_path)['skipped'] == 1 and state(receiver) == snapshot

        collision = scratch / 'collision.cllot'
        changed = deepcopy(source_package)
        changed['lots'][0]['lot']['name'] += ' conflict'
        write(collision, changed)
        lot_conflict = rpc(receiver, 'import_lot', path=collision, ok=False)
        changed['lots'][0]['lot']['id'] = uuid4().hex
        write(collision, changed)
        run_conflict = rpc(receiver, 'import_lot', path=collision, ok=False)
        assert lot_conflict['code'] == run_conflict['code'] == 'CONFLICT' and state(receiver) == snapshot

        legacy_snapshot = deepcopy(source_package)
        lot = legacy_snapshot['lots'][0]
        lot['lot']['id'] = uuid4().hex
        first_input = lot['inputs'][0]
        lot['lot']['legacy_job_id'] = first_input['job']['job_id']
        first_input['legacy_revision'] = first_input['job']['job_revision']
        lot['runs'] = []
        write(collision, legacy_snapshot)
        assert rpc(receiver, 'import_lot', path=collision)['inserted'] == 1
        snapshot = state(receiver)
        lot['lot']['id'] = uuid4().hex
        write(collision, legacy_snapshot)
        legacy_conflict = rpc(receiver, 'import_lot', path=collision, ok=False)
        assert legacy_conflict['code'] == 'CONFLICT' and state(receiver) == snapshot

        unrelated = rpc(receiver, 'create', name=source_package['lots'][0]['lot']['name'])['lot']['id']
        failed_lot = rpc(sender, 'create', name='D5 synthetic payload failure', payload='1')['lot']
        failed_run = rpc(sender, 'solve', id=failed_lot['id'], expected_revision=failed_lot['revision'],
                         request_id=uuid4().hex)['run']
        assert failed_run['ok'] is False and failed_run['state'] == 'FAILED'
        rpc(sender, 'save', id=failed_lot['id'], expected_revision=failed_lot['revision'],
            name=failed_lot['name'], payload='2')  # Keep an unsolved version in the backup.
        arbitrary = scratch / 'arbitrary.clbackup'
        arbitrary.write_text('keep this unrelated content', encoding='utf-8')
        arbitrary_sha = digest(arbitrary)
        rpc(sender, 'backup_library', path=arbitrary, ok=False)
        assert digest(arbitrary) == arbitrary_sha
        protected_file = sender / 'blocked.clbackup'
        rpc(sender, 'backup_library', path=protected_file, ok=False)
        assert not protected_file.exists()
        assert rpc(sender, 'backup_library', path=backup_path)['lots'] == 2
        history = json.loads(backup_path.read_bytes())
        assert rpc(clean, 'restore_library', path=backup_path)['inserted'] == 2
        clean_backup = scratch / 'clean-restored.clbackup'
        rpc(clean, 'backup_library', path=clean_backup)
        assert clean_backup.read_bytes() == backup_path.read_bytes()
        additive = rpc(receiver, 'restore_library', path=backup_path)
        assert (additive['inserted'], additive['skipped']) == (1, 1)
        assert rpc(receiver, 'open', id=unrelated)['lot']['id'] == unrelated
        saved_run = rpc(receiver, 'run', id=failed_lot['id'], run_id=failed_run['id'])['run']
        assert saved_run['state'] == 'FAILED' and saved_run['revision'] == 1
        snapshot = state(receiver)
        bulk_conflict = deepcopy(history)
        addable_lot = deepcopy(next(lot for lot in history['lots'] if lot['runs'][0]['id'] == failed_run['id']))
        addable_lot['lot']['id'] = uuid4().hex
        addable_lot['runs'] = []
        bulk_conflict['lots'] = [addable_lot, next(lot for lot in bulk_conflict['lots'] if lot['lot']['id'] == id_)]
        bulk_conflict['lots'][1]['lot']['name'] += ' conflict'
        full_conflict_path = scratch / 'restore-conflict.clbackup'
        write(full_conflict_path, bulk_conflict)
        assert rpc(receiver, 'restore_library', path=full_conflict_path, ok=False)['code'] == 'CONFLICT'
        assert state(receiver) == snapshot

        refused = validate_rejections(scratch, receiver, source_package, lot_path, history)
        assert state(receiver) == snapshot

        old_backup_hash = digest(backup_path)
        rpc(sender, 'create', name='D5 interrupted newer backup')
        first_backup = scratch / 'not-yet-written.clbackup'
        kill_codes = {
            'new_backup': interrupt('backup_library', sender, first_backup, scratch / 'backup-new.marker'),
            'replacement_backup': interrupt('backup_library', sender, backup_path, scratch / 'backup-old.marker'),
        }
        assert not first_backup.exists() and digest(backup_path) == old_backup_hash
        assert rpc(clean, 'restore_library', path=backup_path)['skipped'] == 2
        assert rpc(sender, 'backup_library', path=backup_path)['lots'] == 3
        assert digest(backup_path) != old_backup_hash

        rpc(restored, 'create', name='D5 unrelated before interrupted restore')
        before_restore = state(restored)
        kill_codes['restore'] = interrupt('restore_library', restored, backup_path, scratch / 'restore.marker')
        assert state(restored) == before_restore
        assert rpc(restored, 'restore_library', path=backup_path)['inserted'] == 3
        assert len(rpc(restored, 'list')['lots']) == 4
        # The two interrupted writes leave only unselected scratch files; the temporary
        # directory is discarded when the harness returns.
        incomplete_files = len(list(scratch.glob('.container-lab-*.tmp')))
        assert incomplete_files == 2

        copied = scratch / 'legacy-files'
        copied.mkdir()
        legacy_source = HERE.parent / 'cancel-timeout/native-timeout-plan.json'
        (copied / 'timeout.json').write_bytes(legacy_source.read_bytes())
        legacy_sender, legacy_receiver = scratch / 'legacy-sender', scratch / 'legacy-receiver'
        assert rpc(legacy_sender, 'import_legacy', path=copied)['report']['imported'] == 1
        [legacy_lot] = rpc(legacy_sender, 'list')['lots']
        legacy_run = legacy_lot['latest_run']
        assert legacy_run['state'] == 'TIMEOUT' and legacy_run['ok'] is True
        legacy_transfer = scratch / 'legacy-timeout.cllot'
        rpc(legacy_sender, 'export_lot', path=legacy_transfer, id=legacy_lot['id'])
        assert rpc(legacy_receiver, 'import_lot', path=legacy_transfer)['inserted'] == 1
        returned = rpc(legacy_receiver, 'run', id=legacy_lot['id'], run_id=legacy_run['id'])['run']
        assert returned['result']['bundle'] == json.loads(legacy_source.read_bytes())

        report = {
            'installer_sha256': INSTALL['setupSha256'],
            'app_sha256': INSTALL['exeSha256'],
            'worker_sha256': digest(ENTRY),
            'source_sha256': digest(SOURCE),
            'round_trip_byte_equivalent': True,
            'repeat_import_unchanged': True,
            'collision_codes': {name: response['code'] for name, response in (
                ('lot', lot_conflict), ('run', run_conflict), ('legacy_job', legacy_conflict),
            )},
            'whole_backup': {'lots': 2, 'clean_round_trip_byte_equivalent': True,
                             'additive_counts': [additive['inserted'], additive['skipped']],
                             'unrelated_retained': True, 'conflicting_restore_atomic': True,
                             'failed_run_survived': saved_run['state'], 'failed_run_version': saved_run['revision']},
            'legacy_timeout_bundle_preserved': True,
            'files_refused_without_mutation': refused,
            'arbitrary_and_internal_output_refused': True,
            'interruption': {'child_termination_codes': kill_codes, 'existing_backup_preserved': True,
                             'new_final_file_absent': True, 'existing_backup_reopened': True,
                             'unselected_temporary_files_cleaned_after_test': incomplete_files,
                             'rollback_libraries_unchanged': True, 'backup_and_restore_retry_succeeded': True},
        }
    (HERE / 'transfer-checks.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=True))


if __name__ == '__main__':
    main()
