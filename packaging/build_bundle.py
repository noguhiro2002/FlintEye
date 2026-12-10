"""Build on each target OS/CPU with vetted native FFmpeg and MediaMTX binaries."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import platform
import tarfile
from release_lib import version, binary_architecture, release_identity
from collect_licenses import collect

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--vendor', type=Path, required=True, help='Directory containing bin/ and THIRD_PARTY_NOTICES.txt')
args = parser.parse_args()
vendor = args.vendor.resolve()
app_version = version()
release_version, release_channel = release_identity()
architecture = {'x86_64': 'amd64', 'amd64': 'amd64', 'aarch64': 'arm64', 'arm64': 'arm64'}.get(platform.machine().lower())
if architecture is None:
    raise SystemExit('Only native x86-64 and ARM64 builds are supported')
suffix = '.exe' if sys.platform == 'win32' else ''
for name in ('ffmpeg', 'ffprobe', 'mediamtx'):
    if not (vendor / 'bin' / (name + suffix)).is_file():
        raise SystemExit(f'Missing native {name} binary')
    if binary_architecture(vendor / 'bin' / (name + suffix)) != architecture:
        raise SystemExit(f'{name} does not match the package CPU architecture')
if not (vendor / 'THIRD_PARTY_NOTICES.txt').is_file():
    raise SystemExit('Provide notices, source/build links and redistribution terms for the exact vendor binaries')
for required in ('licenses', 'corresponding-source.tar.gz', 'vendor-lock.json', 'ffmpeg-buildconf.txt'):
    if not (vendor / required).exists():
        raise SystemExit(f'Missing vendor redistribution material: {required}')
# Fail before packaging if ffmpeg is not suitable for the existing pipelines.
ffmpeg = str(vendor / 'bin' / ('ffmpeg' + suffix))
configuration = subprocess.check_output([ffmpeg, '-hide_banner', '-buildconf'], text=True, stderr=subprocess.STDOUT)
if '--enable-nonfree' in configuration:
    raise SystemExit('FFmpeg --enable-nonfree binaries cannot be redistributed')
sys.path.insert(0, str(ROOT))
from flinteye_app.video_encoders import get_available_encoders
gpu_encoders = {
    ('linux', 'amd64'): {'h264_vaapi', 'h264_nvenc', 'h264_amf', 'h264_qsv'},
    ('linux', 'arm64'): {'h264_vaapi', 'h264_nvenc', 'h264_v4l2m2m'},
    ('win32', 'amd64'): {'h264_nvenc', 'h264_amf', 'h264_qsv', 'h264_mf'},
    ('win32', 'arm64'): {'h264_nvenc', 'h264_mf'},
    ('darwin', 'amd64'): {'h264_videotoolbox'},
    ('darwin', 'arm64'): {'h264_videotoolbox'},
}
missing = ({'libx264'} | gpu_encoders[(sys.platform, architecture)]) - get_available_encoders(ffmpeg)
if missing:
    raise SystemExit(f'FFmpeg missing required encoders: {", ".join(sorted(missing))}')
filters = subprocess.check_output([ffmpeg, '-hide_banner', '-filters'], text=True, stderr=subprocess.STDOUT)
if 'drawtext' not in filters:
    raise SystemExit('FFmpeg must include drawtext')
subprocess.run([sys.executable, str(ROOT / 'packaging/smoke_private_input.py'),
                '--ffmpeg', ffmpeg, '--ffprobe', str(vendor / 'bin' / ('ffprobe' + suffix)),
                '--mediamtx', str(vendor / 'bin' / ('mediamtx' + suffix))], check=True, cwd=ROOT)
subprocess.run(['npm.cmd' if sys.platform == 'win32' else 'npm', 'ci'], cwd=ROOT / 'frontend', check=True)
subprocess.run(['npm.cmd' if sys.platform == 'win32' else 'npm', 'run', 'build'], cwd=ROOT / 'frontend', check=True)
collect(vendor / 'licenses/runtime')
identity = ROOT / 'build/build-info.json'
identity.parent.mkdir(parents=True, exist_ok=True)
commit = os.environ.get('FLINTEYE_REVISION') or os.environ.get('GITHUB_SHA')
dirty = False
if (ROOT / '.git').exists():
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, text=True).strip())
identity.write_text(json.dumps({'version': app_version, 'release': release_version,
                                'channel': release_channel, 'commit': commit, 'dirty': dirty}) + '\n')
sep = os.pathsep
command = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--onedir', '--name', 'FlintEye',
           '--exclude-module', 'readline',
           '--add-data', f'{ROOT / "frontend/dist"}{sep}frontend/dist',
           '--add-data', f'{vendor / "THIRD_PARTY_NOTICES.txt"}{sep}.',
           '--add-data', f'{ROOT / "LICENSE"}{sep}.',
           '--add-data', f'{identity}{sep}.',
           '--add-data', f'{ROOT / "THIRD_PARTY_NOTICES.md"}{sep}.',
           '--add-data', f'{ROOT / "images/icons"}{sep}images/icons',
           '--add-data', f'{ROOT / "flinteye_app/fonts"}{sep}flinteye_app/fonts',
           '--add-data', f'{ROOT / "docs/LAN_ACCESS.md"}{sep}docs',
           '--add-data', f'{ROOT / "docs/LAN_ACCESS.ja.md"}{sep}docs',
           '--add-data', f'{ROOT / "packaging/firewall_windows.ps1"}{sep}packaging',
           '--add-data', f'{ROOT / "packaging/firewall_rules.ps1"}{sep}packaging',
           '--add-data', f'{ROOT / "packaging/elevate_firewall.ps1"}{sep}packaging',
           '--collect-all', 'cryptography',
           '--add-data', f'{vendor / "licenses"}{sep}licenses',
           '--add-data', f'{vendor / "vendor-lock.json"}{sep}.',
           '--add-data', f'{vendor / "ffmpeg-buildconf.txt"}{sep}.',
           '--add-binary', f'{vendor / "bin"}{sep}bin', '--hidden-import', 'tkinter',
           '--hidden-import', 'tkinter.filedialog', '--hidden-import', 'tkinter.messagebox',
           '--collect-all', 'onvif', '--hidden-import',
           'pystray.' + ('_win32' if sys.platform == 'win32' else '_darwin' if sys.platform == 'darwin' else '_xorg')]
for name in ('uvc_to_rtsp', 'ip_camera_to_rtsp', 'multiview_input_to_rtsp', 'multiview_buffer_to_rtsp', 'multiview_raw_compositor', 'multiview_to_rtsp'):
    command += ['--hidden-import', 'flinteye_app.workers.' + name]
if sys.platform in ('win32', 'darwin'): command += ['--windowed']
if sys.platform.startswith('linux'): command += ['--python-option', 'X utf8']
if sys.platform == 'win32': command += ['--icon', str(ROOT/'images/icons/flinteye.ico')]
if sys.platform == 'darwin': command += ['--icon', str(ROOT/'images/icons/flinteye.icns')]
if sys.platform == 'darwin': command += ['--osx-bundle-identifier', 'community.flinteye']
command += [str(ROOT / 'flinteye.py')]
subprocess.run(command, cwd=ROOT, check=True)
if sys.platform.startswith('linux'):
    shutil.copy2(ROOT/'images/icons/flinteye-symbol.png', ROOT/'dist/FlintEye/flinteye.png')
    from native_sources import collect as collect_native_sources
    collect_native_sources(ROOT / 'dist/FlintEye', vendor / 'system-sources', vendor / 'licenses/runtime/system')
    shutil.copytree(vendor / 'licenses', ROOT / 'dist/FlintEye/_internal/licenses', dirs_exist_ok=True)
if sys.platform == 'darwin':
    import plistlib
    info = ROOT / 'dist/FlintEye.app/Contents/Info.plist'
    icon = info.parent / 'Resources/flinteye.icns'
    icon.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'images/icons/flinteye.icns', icon)
    payload = plistlib.loads(info.read_bytes())
    payload.update({'CFBundleIconFile': icon.name,
                    'CFBundleName': 'FlintEye', 'CFBundleDisplayName': 'FlintEye',
                    'FlintEyeReleaseVersion': release_version,
                    'NSCameraUsageDescription': 'FlintEye uses connected cameras for live monitoring and recording.',
                    'NSMicrophoneUsageDescription': 'FlintEye captures sound only for cameras with audio enabled.',
                    'LSMinimumSystemVersion': '14.0',
                    'CFBundleShortVersionString': app_version, 'CFBundleVersion': app_version})
    info.write_bytes(plistlib.dumps(payload))
    from verify_macos import verify_icon, verify_app
    verify_icon(info.parent.parent)
    # Ad-hoc signing is required for local ARM64 executable integrity; no Developer ID/notarization.
    # PyInstaller signs nested native code. Only the outer seal changed above.
    subprocess.run(['codesign', '--force', '--sign', '-', str(ROOT / 'dist/FlintEye.app')], check=True)
    verify_app(ROOT / 'dist/FlintEye.app')
    dmg_contents = ROOT / 'build/dmg-contents'
    if dmg_contents.exists():
        shutil.rmtree(dmg_contents)
    dmg_contents.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / 'dist/FlintEye.app', dmg_contents / 'FlintEye.app', dirs_exist_ok=True, symlinks=True)
    if not (dmg_contents / 'Applications').is_symlink():
        (dmg_contents / 'Applications').symlink_to('/Applications', target_is_directory=True)
    subprocess.run(['hdiutil', 'create', '-ov', '-volname', 'FlintEye', '-srcfolder', str(dmg_contents),
                    str(ROOT / f'dist/FlintEye-{app_version}-macos-{architecture}.dmg')], check=True)
manifest = {str(p.relative_to(vendor)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (vendor / 'bin').rglob('*') if p.is_file()}
(ROOT / 'dist/vendor-sha256.json').write_text(json.dumps(manifest, indent=2) + '\n')
target_os = {'win32': 'windows', 'darwin': 'macos'}.get(sys.platform, 'linux')
source_output = ROOT / f'dist/FlintEye-{app_version}-{target_os}-{architecture}-sources.tar.gz'
if sys.platform.startswith('linux'):
    with tarfile.open(source_output, 'w:gz') as archive:
        archive.add(vendor / 'corresponding-source.tar.gz', arcname='media-sources.tar.gz')
        archive.add(vendor / 'system-sources', arcname='system-sources')
else:
    shutil.copy2(vendor / 'corresponding-source.tar.gz', source_output)
shutil.make_archive(str(ROOT / f'dist/FlintEye-{app_version}-{target_os}-{architecture}-licenses'), 'zip', vendor / 'licenses')
