#!/usr/bin/env python3
'''Dependency-free release checks for the HorrorFirstPersonGASP repository.'''

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'HorrorFirstPersonGASP'
VERSION = '0.4.0-alpha.1'
MANIFEST_NAME = 'release_manifest.json'
DEFAULT_MAX_BYTES = 5 * 1024 * 1024
# Reviewed offline capture of the built-in synthetic demo.
REVIEWED_README_GIF = ('docs/media/stop-review-demo.gif', 'cfebc2fae692f3d3a7a02a10c35b5eb4295581a250dd5228e8c44176d964528a')

# Ordinary source paths from the verified Recorder handoff.
RECORDER_ROOT = 'Plugins/GASPStopRecorder/'
RECORDER_DESCRIPTOR = RECORDER_ROOT + 'GASPStopRecorder.uplugin'
RECORDER_SOURCE = RECORDER_ROOT + 'Source/GASPStopRecorder/'
RECORDER_PLUGIN_FILES = {
    RECORDER_DESCRIPTOR, RECORDER_SOURCE + 'GASPStopRecorder.Build.cs',
    *(RECORDER_SOURCE + 'Private/' + filename for filename in (
        'GASPStopRecorder.cpp', 'StopFrame.cpp', 'StopFrame.h', 'StopWriter.cpp'
    )),
}
RECORDER_FIXTURES = {
    'examples/stop-recorder-synthetic/T0001.json': '5d69e3d204028c05ab0d9aa28f6500fd2316e9cdf7c4c081096bb6be332eb82a',
    'examples/stop-recorder-synthetic/T0002.json': '696f89a015a774dda81f4634d3585264ecaf180a9c1f11ee2f3ff1db6a985a08',
}
RECORDER_REVIEWED_BYTES = {
    RECORDER_DESCRIPTOR: '7491dd2ae82e95904931153e9db3ec65c1672e630c0ff7d68afde903191c7abf',
    **RECORDER_FIXTURES,
}
RECORDER_CSV_HEADER = (
    'batch', 'trial', 'sequence', 'selected_time_s', 'release_elapsed_s', 'pitch_deg', 'result'
)

SKIP_DIRS = {'.git', '__pycache__', '.venv', '.pytest_cache'}

FORBIDDEN_DIRS = {
    'Content',
    'Config',
    'Saved',
    'Intermediate',
    'Binaries',
    'DerivedDataCache',
    'node_modules',
}

FORBIDDEN_SUFFIXES = {
    '.uasset',
    '.umap',
    '.uproject',
    '.fbx',
    '.blend',
    '.t3d',
    '.utrace',
    '.utoc',
    '.jsonl',
    '.dmp',
    '.log',
    '.uplugin',
    '.upluginmanifest',
    '.glb',
    '.gltf',
    '.bvh',
    '.pak',
    '.ucas',
    '.uexp',
    '.ubulk',
    '.dll',
    '.exe',
    '.pdb',
    '.so',
    '.dylib',
    '.lib',
    '.a',
    '.obj',
    '.o',
    '.exp',
    '.modules',
    '.target',
    '.ushaderbytecode',
    '.zip',
    '.7z',
    '.rar',
    '.tar',
    '.gz',
}

MEDIA_SUFFIXES = {
    '.png',
    '.jpg',
    '.jpeg',
    '.gif',
    '.webp',
    '.bmp',
    '.mp4',
    '.mov',
    '.avi',
    '.wav',
    '.mp3',
    '.psd',
}

TEXT_SUFFIXES = {
    '.md',
    '.html',
    '.css',
    '.js',
    '.cjs',
    '.mjs',
    '.txt',
    '.py',
    '.json',
    '.csv',
    '.yml',
    '.yaml',
    '.toml',
    '.ini',
    '.cfg',
    '.h',
    '.cpp',
    '.uplugin',
    '.cs',
    '.ps1',
    '.bat',
    '.sh',
}

TEXT_NAMES = {'.gitattributes', 'LICENSE', '.gitignore', 'README', 'MANIFEST'}

REQUIRED_FILES = [
    '.gitattributes',
    'README.md',
    'README.zh-CN.md',
    'RELEASE_NOTES.md',
    '.github/ISSUE_TEMPLATE/bug_report.md',
    '.github/ISSUE_TEMPLATE/feature_request.md',
    'tools/stop-review/GASP-Stop-Review.html',
    'tools/stop-review/example.csv',
    'tools/stop-review/template.csv',
    'tools/stop-review/README.md',
    'tools/stop-review/README.zh-CN.md',
    'tools/stop-review/tests.cjs',
    'tools/stop-review/smoke.cjs',
    'tools/stop-review/browser.cjs',
    'LICENSE',
    'THIRD_PARTY_NOTICES.md',
    'ASSET_LICENSES.md',
    'INSTALLATION.md',
    'ARCHITECTURE.md',
    'TESTING.md',
    'KNOWN_LIMITATIONS.md',
    'CHANGELOG.md',
    'CONTRIBUTING.md',
    'MANIFEST.md',
    'SECURITY.md',
    'docs/first_person_setup.md',
    'docs/motion_matching_stop_safety.md',
    'docs/horror_locomotion.md',
    'docs/camera_micro_motion.md',
    'docs/troubleshooting.md',
    'docs/evidence.md',
    'docs/reproducibility.md',
    'docs/TUTORIALS.md',
    'docs/REPRODUCIBILITY_MATRIX.md',
    'docs/CLEAN_PROJECT_REPRO_PLAN.md',
    'docs/hla_integration.md',
    'tools/check_release.py',
    'tests/test_check_release.py',
    'examples/README.md',
    'examples/evidence_record.schema.json',
    'examples/synthetic_stop_trials.json',
    'tools/stop_recorder.py',
    'tests/test_stop_recorder.py',
    'docs/stop_recorder.md',
    'docs/stop_recorder.zh-CN.md',
    'docs/recorder_install_acceptance.md',
    'docs/recorder_time_semantics.md',
    'docs/recorder_validation.md',
    'examples/stop-recorder-synthetic/README.md',
    'examples/stop-recorder-synthetic/README.zh-CN.md',
    *sorted(RECORDER_PLUGIN_FILES | RECORDER_FIXTURES.keys()),
]


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    path: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {
            'severity': self.severity,
            'code': self.code,
            'path': self.path,
            'message': self.message,
        }


def relative(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def iter_files(root: Path):
    for path in sorted(root.iterdir(), key=lambda item: item.name):
        if path.is_dir():
            if path.name not in SKIP_DIRS and not path.is_symlink():
                yield from iter_files(path)
        else:
            yield path


def is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def recorder_export(path: Path) -> bool:
    """Recognize generated Recorder files even if the basename was changed."""
    name = path.name.casefold()
    if name.endswith('.sources.json') or re.fullmatch(r'(?:t|snapshot)\d+\.json', name):
        return True
    try:
        if path.suffix.lower() == '.json':
            document = json.loads(path.read_text(encoding='utf-8-sig'))
            return isinstance(document, dict) and document.get('schema') == 'gsr/1'
        if path.suffix.lower() == '.csv':
            with path.open(encoding='utf-8-sig', newline='') as handle:
                rows = csv.reader(handle)
                return tuple(next(rows, [])) == RECORDER_CSV_HEADER and any(
                    row and re.fullmatch(r'R[0-9a-fA-F]{32}', row[0]) for row in rows
                )
    except (ValueError, csv.Error):
        return False  # Encoding is checked separately.
    return False


def scan_forbidden_files(root: Path) -> list[Issue]:
    issues = []
    forbidden = {name.casefold() for name in FORBIDDEN_DIRS}
    for path in iter_files(root):
        rel = relative(root, path)
        if rel.casefold().startswith('plugins/') and rel not in RECORDER_PLUGIN_FILES:
            issues.append(Issue('error', 'UNREVIEWED_PLUGIN_PATH', rel,
                                'Only the reviewed Recorder source paths are included.'))
        if path.suffix.lower() in FORBIDDEN_SUFFIXES and rel != RECORDER_DESCRIPTOR:
            issues.append(Issue('error', 'FORBIDDEN_EXTENSION', rel,
                                'Forbidden asset, archive, log, or executable extension.'))
        if rel in RECORDER_REVIEWED_BYTES:
            if sha256_file(path) != RECORDER_REVIEWED_BYTES[rel]:
                issues.append(Issue('error', 'UNREVIEWED_RECORDER_BYTES', rel,
                                    'Descriptor or synthetic example differs from its reviewed hash.'))
        elif recorder_export(path):
            issues.append(Issue('error', 'RECORDER_EXPORT', rel,
                                'Keep Recorder windows, mappings, and generated CSVs outside the release tree.'))
        if any(part.casefold() in forbidden for part in path.relative_to(root).parts[:-1]):
            issues.append(Issue('error', 'FORBIDDEN_DIRECTORY', rel,
                                'Unreal project or dependency directory must not be included.'))
    return issues


def scan_large_files(root: Path, max_bytes: int = DEFAULT_MAX_BYTES) -> list[Issue]:
    issues = []
    for path in iter_files(root):
        size = path.stat().st_size
        if size > max_bytes:
            issues.append(Issue('error', 'LARGE_FILE', relative(root, path),
                                f'File is {size} bytes; limit is {max_bytes}.'))
    return issues


def scan_media(root: Path) -> list[Issue]:
    issues = []
    for path in iter_files(root):
        if path.suffix.lower() not in MEDIA_SUFFIXES:
            continue
        rel = relative(root, path)
        if rel == REVIEWED_README_GIF[0] and sha256_file(path) == REVIEWED_README_GIF[1]:
            continue
        issues.append(Issue('warning', 'MEDIA_REVIEW_REQUIRED', rel,
                            'Media requires provenance, privacy, and license review.'))
    return issues


ABSOLUTE_PATH = re.compile(r'(?<![\w])(?:[A-Za-z]:[\\/]|\\\\[A-Za-z0-9_.-]+[\\/])')
HOME_PATH = re.compile(r'(?<![\w])/(?:Users|home)/[^/\s]+')
FILE_URL = 'file' + '://'
EMAIL = re.compile(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}')

SECRET_PATTERNS = [
    ('private_key', re.compile(r'BEGIN [A-Z ]*PRIVATE KEY')),
    ('aws_access_key', re.compile(r'AKIA[0-9A-Z]{16}')),
    ('github_fine_grained', re.compile(r'github_pat_[a-zA-Z0-9_]{20,}')),
    ('github_token', re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}')),
    ('openai_key', re.compile(r'sk-[A-Za-z0-9]{20,}')),
    ('generic_secret', re.compile(
        r'(?i)(?:api[_-]?key|secret|password|passwd|token)\s*[:=]\s*[^\s]{6,}'
    )),
]


def scan_text_risks(root: Path) -> list[Issue]:
    issues = []
    for path in iter_files(root):
        if not is_text_file(path):
            continue
        rel = relative(root, path)
        try:
            text = path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            issues.append(Issue('error', 'TEXT_ENCODING', rel,
                                'Text file is not valid UTF-8.'))
            continue
        if chr(0) in text:
            issues.append(Issue('error', 'BINARY_TEXT', rel, 'Source or document contains a NUL byte.'))
        if ABSOLUTE_PATH.search(text):
            issues.append(Issue('error', 'ABSOLUTE_PATH', rel,
                                'Absolute drive or UNC path found.'))
        if HOME_PATH.search(text):
            issues.append(Issue('error', 'HOME_PATH', rel,
                                'User home path found.'))
        if EMAIL.search(text):
            issues.append(Issue('warning', 'EMAIL_REVIEW_REQUIRED', rel,
                                'Review possible email address before distribution.'))
        if FILE_URL in text:
            issues.append(Issue('error', 'FILE_URL', rel,
                                'Local file URL found.'))
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                issues.append(Issue('error', 'POSSIBLE_SECRET', rel,
                                    f'Possible secret pattern: {name}.'))
    return issues


LINK_PATTERN = re.compile(r'!?\[[^\]]*\]\(([^)]+)\)')


def strip_code(text: str) -> str:
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    text = re.sub(r'`[^`]*`', '', text)
    return text


def check_links(root: Path) -> list[Issue]:
    issues = []
    for path in iter_files(root):
        if path.suffix.lower() != '.md':
            continue
        rel = relative(root, path)
        text = strip_code(path.read_text(encoding='utf-8'))
        for match in LINK_PATTERN.finditer(text):
            target = match.group(1).strip()
            if target.startswith('<') and target.endswith('>'):
                target = target[1:-1].strip()
            lowered = target.lower()
            if lowered.startswith(('http://', 'https://', 'mailto:', 'tel:', 'data:', '#')):
                continue
            if target.startswith('/'):
                issues.append(Issue('error', 'ABSOLUTE_LINK', rel,
                                    f'Absolute local link: {target}'))
                continue
            target = target.split('#', 1)[0].split('?', 1)[0]
            if not target:
                continue
            resolved = (path.parent / unquote(target)).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                issues.append(Issue('error', 'LINK_OUTSIDE_ROOT', rel,
                                    f'Link leaves repository: {target}'))
                continue
            if not resolved.exists():
                issues.append(Issue('error', 'BROKEN_LINK', rel,
                                    f'Missing link target: {target}'))
    return issues


def check_required_files(root: Path) -> list[Issue]:
    issues = []
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            issues.append(Issue('error', 'MISSING_REQUIRED_FILE', rel,
                                'Required file is missing.'))
    return issues


def check_license_scope(root: Path) -> list[Issue]:
    issues = []
    license_path = root / 'LICENSE'
    notices_path = root / 'THIRD_PARTY_NOTICES.md'
    scope_path = root / 'ASSET_LICENSES.md'
    if license_path.is_file():
        text = license_path.read_text(encoding='utf-8')
        if (not text.startswith('MIT License\n\nCopyright (c) 2026 Bruce-xzzx\n')
                or 'Permission is hereby granted' not in text
                or 'Scope and carve-out' in text):
            issues.append(Issue('error', 'LICENSE_SCOPE', 'LICENSE',
                                'Use the MIT license text with the approved copyright notice.'))
    if scope_path.is_file():
        text = scope_path.read_text(encoding='utf-8')
        if 'GASP' not in text or '[MIT License](LICENSE)' not in text or 'not included' not in text:
            issues.append(Issue('error', 'ASSET_LICENSE_SCOPE', 'ASSET_LICENSES.md',
                                'Document the MIT file boundary and GASP exclusions.'))
    if notices_path.is_file():
        text = notices_path.read_text(encoding='utf-8').lower()
        if 'not included' not in text:
            issues.append(Issue('error', 'THIRD_PARTY_SCOPE', 'THIRD_PARTY_NOTICES.md',
                                'Third-party notice must state what is not included.'))
    return issues


def build_manifest(root: Path) -> dict[str, object]:
    files = []
    for path in iter_files(root):
        rel = relative(root, path)
        if rel == MANIFEST_NAME:
            continue
        files.append({
            'path': rel,
            'sha256': sha256_file(path),
            'bytes': path.stat().st_size,
        })
    return {
        'schema_version': 1,
        'project': PROJECT,
        'release': VERSION,
        'hash_algorithm': 'sha256',
        'generated_by': 'tools/check_release.py --write-manifest',
        'included_files': files,
        'excluded_categories': [
            'Epic GASP original assets',
            'modified or derived animations and databases',
            'Chooser and Blueprint assets',
            'meshes, skeletons, textures, and maps',
            'packaged builds and backups',
            'raw screenshots, recordings, logs, and traces',
            'HLA, exporter, and screenshot-triage source',
        ],
        'notes': [
            'The manifest lists included files only; it is not a license grant.',
            'The release task did not re-run Unreal Engine tests.',
        ],
    }


def write_manifest(root: Path) -> Path:
    path = root / MANIFEST_NAME
    data = build_manifest(root)
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8'))
    return path


def verify_manifest(root: Path) -> list[Issue]:
    path = root / MANIFEST_NAME
    if not path.is_file():
        return [Issue('error', 'MISSING_MANIFEST', MANIFEST_NAME,
                      'Run --write-manifest to create it.')]
    issues = []
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [Issue('error', 'INVALID_MANIFEST', MANIFEST_NAME, str(exc))]
    if not isinstance(data, dict):
        return [Issue('error', 'INVALID_MANIFEST', MANIFEST_NAME, 'Expected a JSON object.')]
    if (data.get('project'), data.get('release'), data.get('hash_algorithm')) != (
            PROJECT, VERSION, 'sha256'):
        issues.append(Issue('error', 'MANIFEST_METADATA', MANIFEST_NAME,
                            'Unexpected project, version or hash algorithm.'))
    entries = data.get('included_files')
    if not isinstance(entries, list):
        return [Issue('error', 'INVALID_MANIFEST', MANIFEST_NAME,
                      'included_files must be a list.')]
    listed = set()
    for entry in entries:
        if not isinstance(entry, dict):
            issues.append(Issue('error', 'INVALID_MANIFEST_ENTRY', MANIFEST_NAME,
                                'Each entry must be an object.'))
            continue
        rel = entry.get('path')
        expected = entry.get('sha256')
        if not isinstance(rel, str) or not isinstance(expected, str):
            issues.append(Issue('error', 'INVALID_MANIFEST_ENTRY', MANIFEST_NAME,
                                'Each entry needs path and sha256 strings.'))
            continue
        if rel in listed:
            issues.append(Issue('error', 'DUPLICATE_MANIFEST_ENTRY', rel,
                                'Path appears more than once.'))
            continue
        listed.add(rel)
        target = root / rel
        if not target.resolve().is_relative_to(root.resolve()):
            issues.append(Issue('error', 'MANIFEST_PATH', rel,
                                'Manifest path leaves the repository.'))
            continue
        if not target.is_file():
            issues.append(Issue('error', 'MANIFEST_FILE_MISSING', rel,
                                'Manifest entry does not exist.'))
            continue
        actual = sha256_file(target)
        if actual != expected:
            issues.append(Issue('error', 'MANIFEST_HASH_MISMATCH', rel,
                                'SHA-256 does not match the manifest.'))
        expected_bytes = entry.get('bytes')
        if type(expected_bytes) is not int or target.stat().st_size != expected_bytes:
            issues.append(Issue('error', 'MANIFEST_SIZE_MISMATCH', rel,
                                'Byte size does not match the manifest.'))
    for file_path in iter_files(root):
        rel = relative(root, file_path)
        if rel == MANIFEST_NAME:
            continue
        if rel not in listed:
            issues.append(Issue('error', 'UNLISTED_FILE', rel,
                                'File is not listed in the release manifest.'))
    return issues


def run_checks(root: Path, max_bytes: int = DEFAULT_MAX_BYTES) -> list[Issue]:
    root = root.resolve()
    issues = []
    issues.extend(check_required_files(root))
    issues.extend(check_license_scope(root))
    issues.extend(scan_forbidden_files(root))
    issues.extend(scan_large_files(root, max_bytes=max_bytes))
    issues.extend(scan_media(root))
    issues.extend(scan_text_risks(root))
    issues.extend(check_links(root))
    issues.extend(verify_manifest(root))
    return issues


def print_issues(issues: list[Issue]) -> None:
    for issue in issues:
        print(f'{issue.severity.upper():7} {issue.code:24} {issue.path}: {issue.message}')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Check the release candidate.')
    parser.add_argument('--root', type=Path, default=ROOT,
                        help='Repository root (default: parent of tools).')
    parser.add_argument('--write-manifest', action='store_true',
                        help='Regenerate release_manifest.json before checking.')
    parser.add_argument('--json', action='store_true',
                        help='Print issues as JSON.')
    parser.add_argument('--strict', action='store_true',
                        help='Treat warnings as failures.')
    parser.add_argument('--max-bytes', type=int, default=DEFAULT_MAX_BYTES,
                        help='Maximum allowed file size in bytes.')
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        print(f'ERROR: root is not a directory: {root}', file=sys.stderr)
        return 2
    if args.write_manifest:
        write_manifest(root)
        print(f'Wrote {MANIFEST_NAME}')

    issues = run_checks(root, max_bytes=args.max_bytes)
    errors = [issue for issue in issues if issue.severity == 'error']
    warnings = [issue for issue in issues if issue.severity == 'warning']

    if args.json:
        print(json.dumps([issue.as_dict() for issue in issues], indent=2, ensure_ascii=False))
    else:
        print_issues(issues)
        print(f'Summary: {len(errors)} error(s), {len(warnings)} warning(s)')

    if errors:
        return 1
    if args.strict and warnings:
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
