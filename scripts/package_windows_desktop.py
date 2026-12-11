"""Build a per-user Windows desktop installer from the reviewed offline runtime."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'release/desktop'
OUTPUT = RELEASE / 'Container-Lab-Windows-x64-Setup.exe'
BASELINE = ROOT / 'release/Container-Lab-MVP-Windows-x64.zip'
BASELINE_SHA = '98011e46c562c88beeaf3bce6d5adbee8eb53e3e4d6c1b3f75ccb4c5a11d1fdf'
FRAMEWORK = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Microsoft.NET/Framework64/v4.0.30319'
MANIFEST = ROOT / 'packaging/desktop.manifest'
D6_VERSION = ROOT / 'desktop/d6/RELEASE_VERSION'
PRODUCT_PREFIXES = ('app/', 'runtime/python/', 'licenses/', '.cvf/runtime/m1-native/wheelhouse/')
PRODUCT_FILES = {
    'packaging/start_windows_portable.py', 'probes/m1_native_probe.py',
    'reference/handoff-v4.3.1/examples/job_stacked_positive.json',
    'reference/handoff-v4.3.1/qa/check_handoff.py',
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def baseline_files():
    if digest(BASELINE.read_bytes()) != BASELINE_SHA:
        raise ValueError('The reviewed baseline Windows ZIP checksum does not match')
    with zipfile.ZipFile(BASELINE) as archive:
        files = {name: archive.read(name) for name in archive.namelist()
                 if name in PRODUCT_FILES or name.startswith(PRODUCT_PREFIXES)}
        files.pop('app/index.html')
        files['BASELINE-MANIFEST.json'] = archive.read('PACKAGE-MANIFEST.json')
    return files


def compile_exe(sources, output, references, extra=()):
    command = [str(FRAMEWORK / 'csc.exe'), '/nologo', '/platform:x64', '/target:winexe',
               '/optimize+', '/codepage:65001', f'/win32manifest:{MANIFEST}', f'/out:{output}',
               *(f'/reference:{FRAMEWORK / path}' for path in references), *extra,
               *(str(path) for path in sources)]
    subprocess.run(command, cwd=ROOT, check=True)


def read_candidate_version(version_file=D6_VERSION):
    version = version_file.read_text(encoding='utf-8').strip()
    component = r'(0|[1-9][0-9]{0,4})'
    match = re.fullmatch(rf'{component}\.{component}\.{component}-rc\.([1-9][0-9]{{0,4}})', version)
    if not match or any(int(part) > 65534 for part in match.groups()):
        raise ValueError('Expected a Windows-compatible candidate version such as 1.0.0-rc.1')
    return version, '.'.join(match.groups())


def write_version_metadata(path, version, windows_version):
    path.write_text(
        'using System.Reflection;\n'
        '[assembly: AssemblyProduct("Container Lab Desktop")]\n'
        f'[assembly: AssemblyVersion("{windows_version}")]\n'
        f'[assembly: AssemblyFileVersion("{windows_version}")]\n'
        f'[assembly: AssemblyInformationalVersion("{version}")]\n',
        encoding='utf-8',
    )


def write_payload(output, app, edition, source_dirs, sources, version, version_file, guide):
    files = baseline_files()
    files['ContainerLab.exe'] = app.read_bytes()
    files['desktop/solver_bridge.py'] = (ROOT / 'desktop/solver_bridge.py').read_bytes()
    edition_scripts = [script for folder in source_dirs for script in sorted(folder.glob('*.py'))] if edition != 'D1' else []
    for script in edition_scripts:
        files['desktop/d2/' + script.name] = script.read_bytes()
    source_files = sources + edition_scripts + [
        ROOT / 'desktop/solver_bridge.py', ROOT / 'packaging/DesktopSetup.cs', MANIFEST, Path(__file__).resolve(),
    ]
    manifest = {
        'target': 'Windows x64',
        'product': f'Container Lab Desktop {edition}',
        'baseline_zip_sha256': BASELINE_SHA,
        'checkout_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
    }
    if version is not None:
        source_files.extend((version_file, guide))
        files['huong-dan.html'] = guide.read_bytes()
        manifest['version'] = version
    manifest['build_source_sha256'] = {path.relative_to(ROOT).as_posix(): digest(path.read_bytes()) for path in source_files}
    manifest['files'] = {name: {'bytes': len(data), 'sha256': digest(data)} for name, data in sorted(files.items())}
    files['PACKAGE-MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode('utf-8')
    with zipfile.ZipFile(output, 'w') as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return digest(files['ContainerLab.exe']), digest(output.read_bytes())


def build(output=None, edition='D1'):
    compact_candidate = edition == 'D11-RC2'
    base_edition = 'D11' if compact_candidate else edition
    release = RELEASE if base_edition == 'D1' else ROOT / ('release/desktop-' + base_edition.lower())
    version = None
    version_file = guide = None
    if base_edition in ('D6', 'D7', 'D8', 'D9', 'D10', 'D11'):
        edition_dir = ROOT / 'desktop' / base_edition.lower()
        version_file = edition_dir / ('RELEASE_VERSION_RC2' if compact_candidate else 'RELEASE_VERSION')
        guide = edition_dir / ('huong-dan-rc2.html' if compact_candidate else 'huong-dan.html')
        version, windows_version = read_candidate_version(version_file)
        default = release / f'Container-Lab-Desktop-{version}-Windows-x64-Setup.exe'
    elif edition == 'D1':
        default = OUTPUT
    else:
        default = release / f'Container-Lab-Desktop-{edition}-Setup.exe'
    output = output or default
    source_dirs = [ROOT / ('desktop' if edition == 'D1' else 'desktop/d2')]
    symbols = ['DESKTOP_' + base_edition]
    if edition != 'D1':
        generation = int(base_edition[1:])
        source_dirs.extend(ROOT / f'desktop/d{n}' for n in range(3, generation + 1))
        if generation >= 3:
            symbols = [f'DESKTOP_D{n}' for n in range(3, generation + 1)]
    if compact_candidate:
        symbols.append('DESKTOP_D11_RC2')
    defines = '/define:' + ';'.join(symbols)
    sources = [source for folder in source_dirs for source in sorted(folder.glob('*.cs'))]
    if output.suffix.lower() != '.exe' or not output.resolve().is_relative_to(release.resolve()):
        raise ValueError(f'Specify an .exe output under {release}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.desktop-build-', dir=output.parent) as temporary:
        staging = Path(temporary)
        generated_sources = []
        if version is not None:
            metadata = staging / 'ReleaseMetadata.cs'
            write_version_metadata(metadata, version, windows_version)
            generated_sources.append(metadata)
        app = staging / 'ContainerLab.exe'
        compile_exe(sources + generated_sources, app, (
            'WPF/PresentationCore.dll', 'WPF/PresentationFramework.dll', 'WPF/WindowsBase.dll',
            'System.Xaml.dll', 'System.Web.Extensions.dll', 'System.Windows.Forms.dll',
        ), (defines,))
        payload = staging / 'payload.zip'
        app_sha, payload_sha = write_payload(payload, app, edition, source_dirs, sources, version, version_file, guide)
        setup = staging / 'Container-Lab-Windows-x64-Setup.exe'
        compile_exe([ROOT / 'packaging/DesktopSetup.cs'] + generated_sources, setup, (
            'Microsoft.CSharp.dll', 'System.IO.Compression.dll', 'System.IO.Compression.FileSystem.dll',
            'System.Windows.Forms.dll',
        ), (f'/resource:{payload},ContainerLab.Desktop.Payload', defines))
        setup_sha = digest(setup.read_bytes())
        setup.replace(output)
    result = {'installer': str(output), 'installer_sha256': setup_sha,
              'app_sha256': app_sha, 'payload_sha256': payload_sha}
    if version is not None:
        result['version'] = version
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition', choices=('D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10', 'D11', 'D11-RC2'), default='D1')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    build(args.output, args.edition)
