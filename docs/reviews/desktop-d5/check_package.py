"""Verify the installed payload and record local installation effects for the reviewer."""
import hashlib
import json
import os
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
root=HERE.parents[2]
meta=json.loads((HERE/'installation.json').read_bytes())
exe=Path(meta['exe'])
with ZipFile(meta['payload']) as archive:
    names=archive.namelist()
    manifest=json.loads(archive.read('PACKAGE-MANIFEST.json'))
    assert manifest['product']=='Container Lab Desktop D5'
    assert set(names)==set(manifest['files'])|{'PACKAGE-MANIFEST.json'}
    for name in names:
        blob=archive.read(name)
        assert blob==(exe.parent/name).read_bytes()
        if name in manifest['files']:
            assert manifest['files'][name]['sha256']==hashlib.sha256(blob).hexdigest()
    for name,digest in manifest['build_source_sha256'].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
result={'all_installed_files_match':len(names),'exact_source_inputs':manifest['build_source_sha256'],
        'installer_sha256':meta['setupSha256']}
(HERE/'package-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
install_root=exe.parents[2]
baseline=json.loads((HERE/'upgrade-before.json').read_bytes())['programs']
lines=['Existing library: '+str(install_root/'data/library.sqlite3'),'Updated Start shortcut: '+meta['shortcut'],'Final target: '+str(exe)]
for program in sorted((install_root/'app').glob('*/ContainerLab.exe')):
    if program.parent.name in baseline:
        continue
    for folder in (program.parent,install_root/'data/runtime'/program.parent.name):
        if folder.is_dir():
            lines.append('Retained directory: '+str(folder))
            lines.extend(str(f.relative_to(folder)) for f in sorted(folder.rglob('*')) if f.is_file())
(HERE/'installed-files.txt').write_bytes(('\n'.join(lines)+'\n').encode('utf-8'))
