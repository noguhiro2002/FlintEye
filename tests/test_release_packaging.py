"""Release safety: immutable tested artifacts and install failure boundaries."""
from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import struct
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'packaging'))
import release
from container_sources import package_owner
from release_lib import REPOSITORY, version, binary_architecture
from validation_install import prepare as prepare_validation_install


class ReleaseTests(unittest.TestCase):
    def test_published_documentation_pins_current_examples_and_preserves_fix_history(self):
        previous, selected = '1.2.0-preview.3', '1.2.0-preview.4'
        active = ('Current preview **' + previous + '**.\n\n'
                  'bash install.sh --version ' + previous + '\n\n'
                  'FlintEye excludes `Capture screen` inputs in **' + previous + '**; '
                  'older previews prompted for Screen Recording.\n')
        for name in ('docs/INSTALL.md', 'docs/INSTALL.ja.md'):
            rendered = release.render_installation_documentation(name, active, previous, selected)
            self.assertIn('Current preview **' + selected + '**', rendered)
            self.assertIn('--version ' + selected, rendered)
            self.assertIn('inputs in **' + previous + '**', rendered)
        active_list = ('- Public commands install ' + previous + '.\n'
                       '- `Capture screen` inputs are excluded; verify Screen Recording permissions.')
        for name in ('docs/DEVELOPMENT_1_2_0.md', 'docs/DEVELOPMENT_1_2_0.ja.md'):
            rendered = release.render_installation_documentation(name, active_list, previous, selected)
            self.assertNotIn(previous, rendered)
            self.assertIn(selected, rendered)
        historical = 'Previously tested ' + previous
        self.assertEqual(release.render_installation_documentation('docs/DEVICE_QA_FOLLOWUP.md',
                                                                  historical, previous, selected), historical)
        for name in ('docs/RELEASING.md', 'docs/RELEASING.ja.md'):
            example = 'Select `3` for `' + previous + '`.'
            self.assertEqual(release.render_installation_documentation(name, example, previous, selected),
                             'Select `4` for `' + selected + '`.')

    def test_documentation_detects_offline_only_failures_and_different_commands(self):
        from check_docs import link_errors, translation_errors
        guides = {'README.md': '[Installer](packaging/nfpm.yaml)\n\n```sh\ninstall.sh\n```',
                  'README.ja.md': '```sh\ninstall.sh --user\n```'}
        self.assertIn('missing link', link_errors(guides, guides.__contains__)[0])
        self.assertIn('code blocks differ', translation_errors(guides)[0])
        del guides['README.ja.md']
        self.assertIn('missing translation', translation_errors(guides)[0])

    def test_per_os_validation_download_has_pinned_scripts_and_checksums(self):
        prepare_validation_install(self.inputs, self.commit)
        identity = json.loads((self.inputs/'validation-build.json').read_text())
        self.assertEqual(identity['commit'], self.commit)
        for name in ('install.sh', 'install.ps1'):
            self.assertIn(identity['release'], (self.inputs/name).read_text())
            self.assertNotIn('@RELEASE_VERSION@', (self.inputs/name).read_text())
        checksums = dict((line.split('  ', 1)[1], line.split('  ', 1)[0])
                         for line in (self.inputs/'SHA256SUMS').read_text().splitlines())
        for name, expected in checksums.items():
            self.assertEqual(hashlib.sha256((self.inputs/name).read_bytes()).hexdigest(), expected)
        self.assertEqual(identity['packages']['FlintEye-'+version()+'-macos-arm64.dmg'],
                         checksums['FlintEye-'+version()+'-macos-arm64.dmg'])

    def test_debian_diversions_are_not_mistaken_for_package_names(self):
        output = ('diversion by libc6 from: /lib64/ld-linux-x86-64.so.2\n'
                  'diversion by libc6 to: /lib64/ld-linux-x86-64.so.2.usr-is-merged\n'
                  'libc6:amd64: /lib64/ld-linux-x86-64.so.2\n')
        self.assertEqual(package_owner(output), 'libc6:amd64')
        self.assertIsNone(package_owner('diversion by libc6 from: /lib/example\n'))

    def test_native_architecture_detection_does_not_accept_emulation_as_native(self):
        elf = bytearray(64); elf[:6] = b'\x7fELF\x02\x01'; struct.pack_into('<H', elf, 18, 183)
        pe = bytearray(70); pe[:2] = b'MZ'; struct.pack_into('<I', pe, 60, 64)
        pe[64:68] = b'PE\0\0'; struct.pack_into('<H', pe, 68, 0x8664)
        macho = bytearray(64); macho[:4] = b'\xcf\xfa\xed\xfe'; struct.pack_into('<I', macho, 4, 0x0100000C)
        for name, contents, architecture in [('elf', elf, 'arm64'), ('pe', pe, 'amd64'), ('macho', macho, 'arm64')]:
            path = self.root / name; path.write_bytes(contents)
            self.assertEqual(binary_architecture(path), architecture)

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='FlintEye release tests ')
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.inputs = self.root / 'inputs'
        self.inputs.mkdir()
        self.output = self.root / 'release'
        self.commit = 'a' * 40
        for name in release.required_assets(version()) | {'container-amd64.tar.gz', 'container-arm64.tar.gz'}:
            (self.inputs / name).write_bytes(('test artifact: ' + name).encode())
        self.lifecycle = self.root/'lifecycle-artifacts'
        self.write_lifecycle(release.release_identity()[0])

    def write_lifecycle(self, value):
        from lifecycle_report import (Report, STAGES, required_matrix, BROWSER_CHECKS, RETAINED_CHECKS,
                                      NEW_BROWSER_CHECKS, NEW_RETAINED_CHECKS, requires_preview_7_checks,
                                      EVENT_BROWSER_CHECKS, EVENT_RETAINED_CHECKS, requires_preview_8_checks,
                                      PREVIEW_9_BROWSER_CHECKS, PREVIEW_9_RETAINED_CHECKS, requires_preview_9_checks)
        if self.lifecycle.exists(): shutil.rmtree(self.lifecycle)
        for method, runner, arch in required_matrix():
            report = Report(self.lifecycle/f'{method}-{runner}', method=method, release=value, commit=self.commit)
            report.data.update(cpu=arch, runner=runner,
                               platform='darwin' if runner.startswith('macos') else 'windows' if runner.startswith('windows') else 'linux')
            for stage in STAGES: report.stage(stage, 'passed', 'Fixture evidence')
            for name in ('browser', 'retained'):
                target = report.output/name; target.mkdir()
                checks = BROWSER_CHECKS if name == 'browser' else RETAINED_CHECKS
                if requires_preview_7_checks(value):
                    checks = checks | (NEW_BROWSER_CHECKS if name == 'browser' else NEW_RETAINED_CHECKS)
                if requires_preview_8_checks(value):
                    checks = checks | (EVENT_BROWSER_CHECKS if name == 'browser' else EVENT_RETAINED_CHECKS)
                if requires_preview_9_checks(value):
                    checks = checks | (PREVIEW_9_BROWSER_CHECKS if name == 'browser' else PREVIEW_9_RETAINED_CHECKS)
                if name == 'browser' and method == 'source' and runner.startswith('ubuntu'):
                    checks = checks | {'synthetic-USB-and-IP-live-multiview-and-removal',
                                       'desktop-browser-one-use-setup-handoff'}
                (target/'browser.json').write_text(json.dumps({'result': 'passed', 'apiMocked': False,
                    'stages': sorted(checks),
                    'realApiRequests': ['POST /api/v1/setup'], 'identity': {'release': value, 'commit': self.commit, 'dirty': False}}))
            if requires_preview_7_checks(value):
                fixture = report.output/'fixture'; fixture.mkdir()
                (fixture/'onvif-operations.json').write_text(json.dumps([
                    {'endpoint': 'ptz', 'operation': operation, 'profile': 'qa-main'}
                    for operation in ('ContinuousMove', 'Stop')]))
            decoded = [f'recordings/{stream}/test.mp4' for stream in ('qa-camera-1', 'qa-camera-2', 'multiview_1')]
            if requires_preview_9_checks(value):
                layouts = {'automatic': 'multiview_1/test.mp4', 'arranged': 'multiview_1/arranged.mp4'}
                (report.output/'recording-layouts.json').write_text(json.dumps(layouts))
                (report.output/'browser/multiview-layout-samples.json').write_text(json.dumps(layouts))
                decoded.append('recordings/'+layouts['arranged'])
            (report.output/'decoded-recordings.json').write_text(json.dumps(decoded))
            selection = {'relativePath': 'qa-camera-1/test.mp4', 'savedName': 'recording-download.mp4'}
            (report.output/'browser/download-selection.json').write_text(json.dumps(selection))
            (report.output/'browser/recording-download.mp4').write_bytes(b'qa video')
            retained = {'recordings/qa-camera-1/test.mp4': hashlib.sha256(b'qa video').hexdigest()}
            if requires_preview_8_checks(value):
                event_id = 'e'*32
                (report.output/'browser/event-selection.json').write_text(json.dumps({'event_id': event_id, 'clip_index': 0}))
                (report.output/'browser/event-download.mp4').write_bytes(b'qa event video')
                retained[f'event-recordings/{event_id}/0.mp4'] = hashlib.sha256(b'qa event video').hexdigest()
            (report.output/'retained-files.json').write_text(json.dumps(retained))
            (report.output/'decode.log').write_text('')
            (report.output/'recording-audio.json').write_text('{"enabled_camera":[{"codec_name":"pcm_s16be"}],"disabled_camera":[]}')

    def test_download_must_match_the_selected_recording(self):
        download = next(self.lifecycle.rglob('recording-download.mp4'))
        download.write_bytes(b'different clip')
        with self.assertRaisesRegex(ValueError, 'Downloaded bytes differ'):
            release.assemble(self.inputs, self.output, self.commit)

    def test_missing_browser_or_platform_evidence_blocks_assembly(self):
        evidence = next(self.lifecycle.rglob('browser/browser.json'))
        original = json.loads(evidence.read_text())
        evidence.write_text(json.dumps({**original, 'apiMocked': True}))
        with self.assertRaisesRegex(ValueError, 'real API/browser'): release.assemble(self.inputs, self.output, self.commit)
        self.assertFalse(self.output.exists())
        evidence.write_text(json.dumps({**original, 'stages': []}))
        with self.assertRaisesRegex(ValueError, 'Incomplete browser'): release.assemble(self.inputs, self.output, self.commit)
        evidence.write_text(json.dumps(original))
        mixed = self.lifecycle/'source-ubuntu-24.04/browser/browser.json'
        mixed_original = json.loads(mixed.read_text())
        mixed.write_text(json.dumps({**mixed_original, 'stages': sorted(set(mixed_original['stages'])
                                                                      - {'synthetic-USB-and-IP-live-multiview-and-removal'})}))
        with self.assertRaisesRegex(ValueError, 'Incomplete browser'): release.assemble(self.inputs, self.output, self.commit)
        mixed.write_text(json.dumps(mixed_original))
        next(self.lifecycle.rglob('lifecycle.json')).unlink()
        with self.assertRaisesRegex(ValueError, 'Missing lifecycle cases'): release.assemble(self.inputs, self.output, self.commit)

    def test_complete_build_has_version_pinned_scripts_and_public_checksums(self):
        release.assemble(self.inputs, self.output, self.commit)
        manifest = release.verify(self.output, self.commit)
        self.assertEqual(manifest['version'], version())
        for name in ('install.sh', 'install.ps1'):
            text = (self.output / 'public' / name).read_text()
            self.assertNotIn('@RELEASE_VERSION@', text)
            self.assertIn(version(), text)
        with zipfile.ZipFile(self.output / 'public/documentation.zip') as docs:
            self.assertIn('docs/ACCEPTANCE.ja.md', docs.namelist())
            self.assertIn('docs/INSTALL.ja.md', docs.namelist())
            self.assertIn('images/FlintEyeLogo-white.png', docs.namelist())
            self.assertNotIn('.env', docs.namelist())
            for name in ('packaging/nfpm.yaml', 'packaging/stop_windows.ps1'):
                self.assertEqual(docs.read(name), (ROOT / name).read_bytes())
            for suffix in ('', '.ja'):
                text = docs.read(f'docs/RELEASE_NOTES{suffix}.md').decode()
                self.assertIn('# FlintEye v' + manifest['release_version'], text)
                self.assertNotIn('<!-- build-metadata -->', text)
                self.assertNotRegex(text, r'@[A-Z_]+@')
        self.assertIn(self.commit, (self.output / 'public/ACCEPTANCE.ja.md').read_text())

    def test_missing_platform_or_sources_cannot_be_assembled(self):
        (self.inputs / f'FlintEye-{version()}-windows-arm64-sources.tar.gz').unlink()
        with self.assertRaisesRegex(ValueError, 'Missing artifacts'):
            release.assemble(self.inputs, self.output, self.commit)
        self.assertFalse(self.output.exists())

    def test_modified_installer_and_foreign_commit_are_rejected(self):
        release.assemble(self.inputs, self.output, self.commit)
        with self.assertRaisesRegex(ValueError, 'different commit'):
            release.verify(self.output, 'b' * 40)
        package = self.output / 'public' / f'FlintEye-{version()}-linux-amd64.deb'
        package.write_bytes(b'changed after testing')
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            release.verify(self.output, self.commit)

    def test_added_files_cannot_sneak_into_a_tested_release(self):
        release.assemble(self.inputs, self.output, self.commit)
        (self.output / 'public/unreviewed.exe').write_bytes(b'unreviewed')
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            release.verify(self.output)

    def test_publication_requires_public_repo_matching_trusted_run_and_signoff(self):
        repo = {'full_name': REPOSITORY, 'private': False, 'visibility': 'public', 'default_branch': 'main'}
        run = {'path': '.github/workflows/build-release.yml', 'event': 'workflow_dispatch',
               'conclusion': 'success', 'head_sha': self.commit, 'head_branch': 'main',
               'head_repository': {'full_name': REPOSITORY}}
        kwargs = dict(commit=self.commit, enabled=True, tested=True, licenses_reviewed=True, ref='refs/heads/main')
        release.validate_publish_context(repo, run, **kwargs)
        release.validate_publish_context(repo, {**run, 'event': 'push'}, **kwargs)
        cases = [('private repository', {**repo, 'private': True}, run, kwargs),
                 ('wrong commit', repo, {**run, 'head_sha': 'b' * 40}, kwargs),
                 ('pull request', repo, {**run, 'event': 'pull_request'}, kwargs),
                 ('other branch push', repo, {**run, 'event': 'push', 'head_branch': 'feature'}, kwargs),
                 ('fork', repo, {**run, 'head_repository': {'full_name': 'other/FlintEye'}}, kwargs),
                 ('no device checks', repo, run, {**kwargs, 'tested': False}),
                 ('no license review', repo, run, {**kwargs, 'licenses_reviewed': False}),
                 ('publication disabled', repo, run, {**kwargs, 'enabled': False})]
        for label, repository, build, arguments in cases:
            with self.subTest(label=label), self.assertRaises(ValueError):
                release.validate_publish_context(repository, build, **arguments)


    def test_private_channel_requires_private_repo_and_same_trusted_commit(self):
        repo = {'full_name': REPOSITORY, 'private': True, 'visibility': 'private', 'default_branch': 'main'}
        run = {'path': '.github/workflows/build-release.yml', 'event': 'workflow_dispatch',
               'conclusion': 'success', 'head_sha': self.commit, 'head_branch': 'main',
               'head_repository': {'full_name': REPOSITORY}}
        kwargs = dict(commit=self.commit, enabled=False, tested=False, licenses_reviewed=False,
                      ref='refs/heads/main', channel='private-test')
        release.validate_publish_context(repo, run, **kwargs)
        with self.assertRaises(ValueError):
            release.validate_publish_context({**repo, 'private': False, 'visibility': 'public'}, run, **kwargs)
        with self.assertRaises(ValueError):
            release.validate_publish_context(repo, {**run, 'head_sha': 'b'*40}, **kwargs)

    def test_public_preview_can_be_published_for_device_acceptance(self):
        repo = {'full_name': REPOSITORY, 'private': False, 'visibility': 'public', 'default_branch': 'main'}
        run = {'path': '.github/workflows/build-release.yml', 'event': 'workflow_dispatch',
               'conclusion': 'success', 'head_sha': self.commit, 'head_branch': 'main',
               'head_repository': {'full_name': REPOSITORY}}
        arguments = dict(commit=self.commit, enabled=True, tested=True, licenses_reviewed=True,
                         ref='refs/heads/main', channel='public-preview')
        release.validate_publish_context(repo, run, **arguments)
        release.validate_publish_context(repo, run, **{**arguments, 'tested': False})
        for field in ('enabled', 'licenses_reviewed'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                release.validate_publish_context(repo, run, **{**arguments, field: False})

    def test_publication_can_update_docs_but_cannot_replace_tested_application(self):
        release.validate_publication_revision(self.commit, 'b'*40,
                                             ['README.md', 'docs/INSTALL.md', 'packaging/publish_release.py'])
        for name in ('flinteye_app/cli.py', 'frontend/src/App.tsx', 'requirements.txt',
                     'Dockerfile', 'packaging/windows.iss', 'packaging/install.sh',
                     'LICENSE', 'images/demo.gif', 'docs/../flinteye_app/cli.py'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                release.validate_publication_revision(self.commit, 'b'*40, [name])

    def test_documentation_is_identical_across_publication_phases(self):
        from unittest.mock import patch
        source = self.root/'docs-source'; (source/'docs').mkdir(parents=True)
        (source/'images').mkdir(); (source/'.github').mkdir()
        (source/'packaging').mkdir()
        (source/'packaging/acceptance-1.2.0.json').write_text('{}')
        (source/'packaging/nfpm.yaml').write_text('name: flinteye')
        (source/'packaging/stop_windows.ps1').write_text('# Windows maintenance')
        font_license = source/'flinteye_app/fonts/OFL.txt'
        font_license.parent.mkdir(parents=True)
        font_license.write_text('Font license fixture')
        for name in ('README.md', 'README.ja.md', 'LICENSE', 'THIRD_PARTY_NOTICES.md', 'docs/INSTALL.md'):
            (source/name).write_text('Retained text: '+name)
        previous, selected = '1.2.0-preview.3', '1.2.0-preview.4'
        original = f'Current preview **{previous}**.\nhttps://github.com/{REPOSITORY}/releases/download/v{previous}/install.sh\n'
        for name in ('README.md', 'README.ja.md', 'docs/INSTALL.md'):
            (source/name).write_text(original)
        logo = b'\x89PNG binary fixture\0'
        (source/'images/logo.png').write_bytes(logo)
        screenshot = source/'images/preview10/basic-cameras.png'
        screenshot.parent.mkdir()
        screenshot.write_bytes(b'\x89PNG screenshot fixture\0')
        with patch('release.ROOT', source):
            release.write_documentation(self.root/'first.zip', release=selected)
            for path in source.rglob('*.md'):
                os.utime(path, (1_700_000_000, 1_700_000_000))
            release.write_documentation(self.root/'second.zip', release=selected)
        self.assertEqual((self.root/'first.zip').read_bytes(), (self.root/'second.zip').read_bytes())
        self.assertEqual((source/'README.md').read_text(), original)
        with zipfile.ZipFile(self.root/'first.zip') as archive:
            for name in ('README.md', 'README.ja.md', 'docs/INSTALL.md'):
                self.assertEqual(archive.read(name).decode(), original.replace(previous, selected))
            self.assertEqual(archive.read('LICENSE'), (source/'LICENSE').read_bytes())
            self.assertEqual(archive.read('images/logo.png'), logo)
            self.assertEqual(archive.read('images/preview10/basic-cameras.png'), screenshot.read_bytes())
            self.assertEqual(archive.read('flinteye_app/fonts/OFL.txt'), font_license.read_bytes())

    def test_stable_requires_every_p1_case_but_preview_discloses_pending_devices(self):
        root = self.root/'acceptance-source'; (root/'packaging').mkdir(parents=True)
        path = root/'packaging/acceptance-1.2.0.json'
        data = {'version': version(), 'commit': self.commit,
                'cases': {name: {'status': 'passed', 'evidence': 'https://example.test/qa/'+name} for name in release.ACCEPTANCE_CASES}}
        path.write_text(json.dumps(data))
        release.check_development_acceptance(self.commit, root=root)
        case = 'native-menus-and-accessibility'; data['cases'][case]['status'] = 'pending'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'pending or failed'): release.check_development_acceptance(self.commit, root=root)
        self.assertFalse(release.check_development_acceptance(self.commit, root=root, channel='public-preview'))
        with self.assertRaisesRegex(ValueError, 'pending or failed'):
            release.check_development_acceptance(self.commit, root=root, channel='public-preview', tested=True)
        with self.assertRaisesRegex(ValueError, 'commit'): release.check_development_acceptance('b'*40, root=root)
        data['cases']['all-native-architectures']['status'] = 'pending'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'complete native build'):
            release.check_development_acceptance(self.commit, root=root, channel='public-preview')
        data['cases']['all-native-architectures']['status'] = 'passed'
        for invalid in ({'status': 'failed', 'evidence': 'known failure'}, {'status': 'passed', 'evidence': ''}):
            data['cases'][case] = invalid; path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'failed or missing evidence'):
                release.check_development_acceptance(self.commit, root=root, channel='public-preview')

    def test_preview_13_device_results_are_bound_to_one_approved_build_and_run(self):
        from unittest.mock import patch
        root = self.root / 'owner-acceptance'
        (root / 'packaging').mkdir(parents=True)
        path = root / 'packaging/acceptance-1.2.0.json'
        original = {'version': '1.2.0', 'commit': release.PREVIEW_13_BUILD,
                    'cases': {case: {'status': 'passed', 'evidence': 'Preview 13 ' + case}
                              for case in release.ACCEPTANCE_CASES}}
        current = {key: {**item, 'tested_commit': release.PREVIEW_13_BUILD}
                   for key, item in original['cases'].items()}
        current['all-native-architectures'] = {'status': 'passed', 'evidence': 'stable CI'}
        decision = {'method': 'owner-approved-preview-results', 'tested_release': '1.2.0-preview.13',
                    'tested_commit': release.PREVIEW_13_BUILD, 'retested_on_build': False,
                    'accepted_on': '2026-12-13', 'build_run_id': '49064499190'}
        record = {'version': '1.2.0', 'commit': release.STABLE_120_BUILD,
                  'device_acceptance': decision, 'cases': current}

        def verify(*, run='49064499190', channel='stable'):
            path.write_text(json.dumps(record))
            return release.check_development_acceptance(record['commit'], root=root, channel=channel,
                                                        tested=True, run_id=run)

        with patch('release.subprocess.check_output', return_value=json.dumps(original)) as show:
            self.assertTrue(verify())
            show.assert_called_once_with(['git', 'show', release.STABLE_120_BUILD +
                                          ':packaging/acceptance-1.2.0.json'], cwd=root)
            with self.assertRaises(ValueError):
                verify(run='49064499191')
            with self.assertRaises(ValueError):
                verify(channel='public-preview')
            with patch.dict(record, commit='c'*40), self.assertRaises(ValueError):
                verify()
            with patch.dict(decision, retested_on_build=True), self.assertRaises(ValueError):
                verify()
            with patch.dict(current['lan-mobile'], evidence='new claim'), self.assertRaises(ValueError):
                verify()
            with patch.dict(current['all-native-architectures'], status='pending'), self.assertRaises(ValueError):
                verify()
            with patch.dict(original['cases']['windows-owner-startup'], status='pending'):
                show.return_value = json.dumps(original)
                with self.assertRaises(ValueError):
                    verify()

    def test_actions_rejects_workflow_mismatch_before_distribution(self):
        release.validate_publication_revision(self.commit, 'b'*40, ['docs/INSTALL.md'], workflow_token=True)
        with self.assertRaisesRegex(ValueError, 'GITHUB_TOKEN'):
            release.validate_publication_revision(self.commit, 'b'*40,
                                                 ['.github/workflows/publish-release.yml'], workflow_token=True)
        release.validate_publication_revision(self.commit, 'b'*40, ['.github/workflows/publish-release.yml'])

    def test_release_lookup_includes_unpublished_drafts_and_all_pages(self):
        from publish_release import find_release
        from unittest.mock import patch
        draft = {'tag_name': 'v1.1.3-preview.1', 'draft': True, 'id': 42}
        with patch('publish_release.run', return_value=json.dumps([[{'tag_name': 'older'}], [draft]])) as query:
            self.assertEqual(find_release(draft['tag_name']), draft)
            self.assertIn('--paginate', query.call_args.args)
            self.assertIsNone(find_release('missing'))
        with patch('publish_release.run', return_value=json.dumps([[draft], [draft]])):
            with self.assertRaisesRegex(ValueError, 'Multiple releases'):
                find_release(draft['tag_name'])

    def test_preview_distribution_matches_embedded_build_identity(self):
        from publish_release import prepare, finalize
        from unittest.mock import patch
        with patch('release.release_identity', return_value=(version()+'-preview.2', 'preview')):
            self.write_lifecycle(version()+'-preview.2')
            release.assemble(self.inputs, self.output, self.commit)
        original = release.verify(self.output, self.commit)
        with self.assertRaisesRegex(ValueError, 'embedded release'):
            prepare(self.output, self.root/'wrong-number', self.commit, original['run_id'], 'public-preview', '1')
        selected = self.root/'selected-preview'
        publication = 'b'*40
        metadata = prepare(self.output, selected, self.commit, original['run_id'], 'public-preview', '2',
                           publication_commit=publication)
        finalize(selected, metadata)
        self.assertEqual(metadata['tag'], 'v'+version()+'-preview.2')
        self.assertIn(version()+'-preview.2', (selected/'install.sh').read_text())
        self.assertIn('UNDER DEVELOPMENT', (selected/'RELEASE-NOTES.en.md').read_text())
        self.assertIn('Real-device acceptance is still in progress', (selected/'RELEASE-NOTES.en.md').read_text())
        guide = f'https://github.com/noguhiro2002/FlintEye/blob/{publication}/docs/USER_GUIDE'
        english = (selected/'RELEASE-NOTES.en.md').read_text()
        japanese = (selected/'RELEASE-NOTES.ja.md').read_text()
        self.assertIn(f'{guide}.md#event-recordings', english)
        self.assertIn(f'{guide}.ja.md#event-recordings', japanese)
        self.assertIn(f'/releases/download/{metadata["tag"]}/RELEASE-NOTES.ja.md', english)
        self.assertIn(f'/releases/download/{metadata["tag"]}/RELEASE-NOTES.en.md', japanese)
        self.assertTrue(metadata['device_acceptance_pending'])
        with zipfile.ZipFile(selected/'documentation.zip') as archive:
            for suffix in ('', '.ja'):
                readme = archive.read(f'README{suffix}.md').decode()
                self.assertIn(f'releases/download/{metadata["tag"]}/install.ps1', readme)
                self.assertNotIn('-preview.2-preview.', readme)
                guide = archive.read(f'docs/INSTALL{suffix}.md').decode()
                self.assertIn('--version ' + metadata['tag'][1:], guide)
                self.assertIn('1.2.0-preview.3', guide)
                self.assertNotIn('1.2.0-preview.2-preview.3', guide)
                notes = archive.read(f'docs/RELEASE_NOTES{suffix}.md').decode()
                self.assertIn('FlintEye-' + version() + '-windows-amd64-setup.exe', notes)
                self.assertIn(metadata['image'], notes)
        self.assertEqual(release.verify(self.output, self.commit), original)

    def test_public_preview_cannot_publish_with_private_package_or_changed_assets(self):
        from publish_release import finish_publication
        from types import SimpleNamespace
        from unittest.mock import patch
        args = SimpleNamespace(channel='public-preview', output=self.root/'selected')
        metadata = {'tag': 'v'+version()+'-preview.1'}
        draft = {'draft': True, 'target_commitish': self.commit, 'id': 42}
        for failing_check in ('check_visibility', 'verify_remote_assets'):
            with patch('publish_release.find_release', return_value=draft), \
                 patch('publish_release.verify_container_receipt'), \
                 patch('publish_release.check_visibility'), \
                 patch('publish_release.verify_remote_assets'), \
                 patch('publish_release.'+failing_check, side_effect=ValueError('invalid')), \
                 patch('publish_release.subprocess.run') as mutation:
                with self.assertRaises(ValueError):
                    finish_publication(args, metadata, self.commit)
                mutation.assert_not_called()

    def test_public_preview_is_prerelease_and_never_moves_latest(self):
        from publish_release import finish_publication
        from types import SimpleNamespace
        from unittest.mock import patch
        selected = self.root/'selected'; selected.mkdir()
        args = SimpleNamespace(channel='public-preview', output=selected)
        metadata = {'tag': 'v'+version()+'-preview.1', 'container_digest': 'sha256:'+'a'*64}
        responses = [
            {'draft': False, 'prerelease': True, 'html_url': 'https://github.com/'+REPOSITORY+'/releases/tag/'+metadata['tag']},
            {'object': {'type': 'commit', 'sha': self.commit}},
        ]
        with patch('publish_release.api', side_effect=responses), \
             patch('publish_release.find_release', return_value={'draft': True, 'target_commitish': self.commit, 'id': 42}), \
             patch('publish_release.verify_container_receipt'), \
             patch('publish_release.check_visibility'), \
             patch('publish_release.verify_remote_assets'), \
             patch('publish_release.subprocess.run') as mutation:
            finish_publication(args, metadata, self.commit)
        mutation.assert_called_once()
        command = mutation.call_args.args[0]
        self.assertIn('--prerelease=true', command)
        self.assertIn('--latest=false', command)

    def test_stable_installs_and_documentation_agree_with_the_tested_build(self):
        from publish_release import prepare, finalize
        from unittest.mock import patch
        with patch('release.release_identity', return_value=(version(), 'stable')):
            self.write_lifecycle(version())
            release.assemble(self.inputs, self.output, self.commit)
        run_id = release.verify(self.output, self.commit)['run_id']
        selected = self.root/'selected'
        metadata = prepare(self.output, selected, self.commit, run_id, 'stable', '13', tested=True)
        finalize(selected, metadata)
        self.assertEqual(metadata['tag'], 'v' + version())
        self.assertFalse(metadata['device_acceptance_pending'])
        for name in ('compose.yaml', 'compose.desktop.yaml'):
            text = (selected / name).read_text()
            self.assertIn(metadata['image'] + '}', text)
            self.assertNotIn('-preview.', text)
        with zipfile.ZipFile(selected/'documentation.zip') as archive:
            for language, suffix in (('en', ''), ('ja', '.ja')):
                readme = archive.read(f'README{suffix}.md').decode()
                self.assertIn(f'releases/download/v{version()}/install.sh', readme)
                self.assertIn(f'FlintEye {version()} · stable', readme)
                offline = archive.read(f'docs/RELEASE_NOTES{suffix}.md').decode()
                online = (selected / f'RELEASE-NOTES.{language}.md').read_text()
                for text in (offline, online):
                    self.assertIn(self.commit, text)
                    self.assertIn(metadata['image'], text)
                    self.assertNotIn('UNDER DEVELOPMENT', text)
                    self.assertNotIn('<!-- build-metadata -->', text)
                    self.assertNotRegex(text, r'@[A-Z_]+@')
                self.assertIn(f'](USER_GUIDE{suffix}.md#video-encoders)', offline)
                self.assertIn(f'/blob/{self.commit}/docs/USER_GUIDE{suffix}.md#video-encoders', online)

    def test_stable_checks_latest_container_digest_after_updating_tag(self):
        from publish_release import finish_publication, IMAGE
        from types import SimpleNamespace
        from unittest.mock import patch
        args = SimpleNamespace(channel='stable', output=self.root)
        metadata = {'tag': 'v'+version(), 'container_digest': 'sha256:'+'a'*64}
        responses = [{'draft': False, 'prerelease': False, 'html_url': 'https://github.com/'+REPOSITORY},
                     {'id': 42}, {'object': {'type': 'commit', 'sha': self.commit}}]
        with patch('publish_release.api', side_effect=responses * 2), \
             patch('publish_release.find_release', return_value={'draft': True, 'target_commitish': self.commit, 'id': 42}), \
             patch('publish_release.verify_container_receipt'), \
             patch('publish_release.check_visibility'), \
             patch('publish_release.verify_remote_assets'), \
             patch('publish_release.registry_descriptor', side_effect=[{'digest': metadata['container_digest']},
                                                                       {'digest': 'sha256:'+'b'*64}]) as inspect, \
             patch('publish_release.subprocess.run') as mutation:
            finish_publication(args, metadata, self.commit)
            self.assertIn('--latest=true', mutation.call_args_list[0].args[0])
            self.assertIn(IMAGE+'@'+metadata['container_digest'], mutation.call_args.args[0])
            inspect.assert_called_once_with(IMAGE + ':latest')
            with self.assertRaisesRegex(ValueError, 'latest'):
                finish_publication(args, metadata, self.commit)

    def test_private_assets_are_derived_without_changing_tested_bundle(self):
        from publish_release import prepare, finalize
        release.assemble(self.inputs, self.output, self.commit)
        original = release.verify(self.output, self.commit)
        selected = self.root/'selected'
        metadata = prepare(self.output, selected, self.commit, original['run_id'], 'private-test', '1')
        finalize(selected, metadata)
        self.assertFalse((selected/'install.sh').exists())
        self.assertFalse((selected/'install.ps1').exists())
        self.assertTrue((selected/'RELEASE-NOTES.ja.md').is_file())
        self.assertEqual(metadata['tag'], 'v'+version()+'-preview.1')
        self.assertEqual(release.verify(self.output,self.commit),original)
        checksums=(selected/'SHA256SUMS').read_text().splitlines()
        from release_lib import digest
        self.assertEqual(checksums,[f'{digest(p)}  {p.name}' for p in sorted(selected.iterdir()) if p.name!='SHA256SUMS'])
        with self.assertRaisesRegex(ValueError,'run ID'):
            prepare(self.output,self.root/'wrong-run',self.commit,'foreign','private-test','1')

    def test_remote_asset_verification_requires_exact_names_sizes_and_digests(self):
        from publish_release import verify_remote_assets
        from release_lib import digest
        from unittest.mock import patch
        selected=self.root/'remote-test';selected.mkdir()
        artifact=selected/'package.exe';artifact.write_bytes(b'tested payload')
        asset={'name':artifact.name,'size':artifact.stat().st_size,'digest':'sha256:'+digest(artifact)}
        with patch('publish_release.run',return_value=json.dumps([[asset]])):
            verify_remote_assets(123,selected)
        for invalid in ({**asset,'digest':'sha256:'+'0'*64},{**asset,'size':1},{**asset,'name':'other.exe'}):
            with patch('publish_release.run',return_value=json.dumps([[invalid]])), patch('publish_release.time.sleep'), self.assertRaises(ValueError):
                verify_remote_assets(123,selected)

    def test_stable_order_ignores_latest_preview_but_not_newer_stable(self):
        from check_release_order import check_order
        check_order('1.1.1',[{'tag_name':'v1.1.1-preview.1'},{'tag_name':'v1.1.0'}])
        with self.assertRaises(ValueError):
            check_order('1.1.1',[{'tag_name':'v1.1.2'}])
        from publish_release import release_version
        for value in ('0','../tag','1;echo','-1','1.1'):
            with self.assertRaises(ValueError):release_version('private-test',value)


class ContainerDistributionTests(unittest.TestCase):
    def test_registry_publication_reuses_only_matching_images_and_selects_index_format(self):
        from unittest.mock import patch
        from publish_release import DOCKER_MANIFEST, OCI_MANIFEST, distribute_containers
        from release_lib import ARCHES, IMAGE

        commit = 'a' * 40
        image = IMAGE + ':1.2.0-preview.7'
        tags = {arch: image + '-' + arch for arch in ARCHES}
        image_ids = {arch: 'sha256:' + char * 64 for arch, char in zip(ARCHES, ('1', '2'))}
        manifest_digests = {arch: 'sha256:' + char * 64 for arch, char in zip(ARCHES, ('3', '4'))}
        index_digest = 'sha256:' + '5' * 64
        labels = {
            'org.opencontainers.image.revision': commit,
            'org.opencontainers.image.version': version(),
            'org.opencontainers.image.source': 'https://github.com/' + REPOSITORY,
        }
        index = {'manifests': [
            {'digest': manifest_digests[arch], 'platform': {'architecture': arch, 'os': 'linux'}}
            for arch in ARCHES
        ]}
        for scenario in ('resume-docker', 'resume-index', 'fresh-oci', 'mismatched-architecture'):
            with self.subTest(scenario=scenario):
                descriptors = {
                    arch: {'digest': manifest_digests[arch],
                           'mediaType': OCI_MANIFEST if scenario == 'fresh-oci' else DOCKER_MANIFEST}
                    for arch in ARCHES
                }
                registry = {tags['amd64']: descriptors['amd64']} if scenario != 'fresh-oci' else {}
                if scenario == 'resume-index':
                    registry.update({tags['arm64']: descriptors['arm64'], image: {'digest': index_digest}})

                def read_registry(reference, *, missing=False):
                    return registry.get(reference) if missing else registry[reference]

                def command_output(*command):
                    if command[:3] == ('docker', 'image', 'inspect'):
                        arch = command[-1].rsplit('-', 1)[1]
                        return json.dumps([{'Architecture': arch, 'Os': 'linux',
                                            'Config': {'Labels': labels}, 'Id': image_ids[arch]}])
                    if command == ('docker', 'buildx', 'imagetools', 'inspect', IMAGE + '@' + index_digest, '--raw'):
                        return json.dumps(index)
                    arch = next(arch for arch in ARCHES if IMAGE + '@' + manifest_digests[arch] in command)
                    if command[-1] == '--raw':
                        config_id = 'sha256:' + '9' * 64 if scenario == 'mismatched-architecture' else image_ids[arch]
                        return json.dumps({'config': {'digest': config_id}})
                    return json.dumps({'architecture': arch, 'config': {'Labels': labels}})

                def docker_command(command, *, check):
                    if command[1] == 'push':
                        tag = command[-1]
                        registry[tag] = descriptors[tag.rsplit('-', 1)[1]]
                    if command[1:4] == ['buildx', 'imagetools', 'create']:
                        registry[image] = {'digest': index_digest}

                metadata = {'image': image, 'channel': 'public-preview', 'publication_commit': 'b' * 40}
                with (patch('publish_release.registry_descriptor', side_effect=read_registry),
                      patch('publish_release.run', side_effect=command_output),
                      patch('publish_release.subprocess.run', side_effect=docker_command) as docker):
                    if scenario == 'mismatched-architecture':
                        with self.assertRaisesRegex(ValueError, 'does not match the tested image ID'):
                            distribute_containers(Path('/verified-bundle'), metadata, commit, has_package=True)
                    else:
                        distribute_containers(Path('/verified-bundle'), metadata, commit, has_package=True)
                        self.assertEqual(metadata['container_digest'], index_digest)
                        self.assertEqual({arch: item['image_id'] for arch, item in metadata['container_architectures'].items()},
                                         image_ids)
                commands = [call.args[0] for call in docker.call_args_list]
                pushes = [command[-1] for command in commands if command[1] == 'push']
                creates = [command for command in commands if command[1:4] == ['buildx', 'imagetools', 'create']]
                expected_pushes = {'resume-docker': [tags['arm64']], 'fresh-oci': list(tags.values())}
                self.assertEqual(pushes, expected_pushes.get(scenario, []))
                if scenario in ('resume-docker', 'fresh-oci'):
                    self.assertEqual(len(creates), 1)
                    self.assertEqual('--annotation' in creates[0], scenario == 'fresh-oci')
                    self.assertEqual(creates[0][-2:], [IMAGE + '@' + manifest_digests[arch] for arch in ARCHES])
                else:
                    self.assertEqual(creates, [])


@unittest.skipUnless(sys.platform.startswith('linux') and shutil.which('bash'), 'Linux shell installer checks')
class ShellInstallerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='FlintEye install tests ')
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.bin = self.root / 'bin'; self.bin.mkdir()
        self.payload = self.root / 'payload'; self.payload.mkdir()
        self.env = {**os.environ, 'PATH': str(self.bin) + os.pathsep + os.environ['PATH'],
                    'TEST_PAYLOAD': str(self.payload), 'TEST_MARKER': str(self.root / 'installed'),
                    'TEST_URLS': str(self.root / 'urls')}
        self.command('id', 'echo 1000')
        self.command('uname', 'if [ "${1:-}" = -m ]; then echo x86_64; else echo Linux; fi')
        self.command('pgrep', 'exit 1')
        self.command('sudo', 'printf "%s\\n" "$*" > "$TEST_MARKER"')
        self.command('curl', '''out='' head=0
while [ "$#" -gt 0 ]; do
  case "$1" in
    --output) out=$2; shift 2 ;;
    --head) head=1; shift ;;
    *) url=$1; shift ;;
  esac
done
printf '%s\\n' "$url" >> "$TEST_URLS"
if [ "$head" = 1 ]; then printf 'HTTP/1.1 200 OK\\r\\nContent-Length: 17\\r\\n\\r\\n'; exit 0; fi
cp "$TEST_PAYLOAD/${url##*/}" "$out"''')

    def command(self, name, body):
        path = self.bin / name
        path.write_text('#!/bin/bash\nset -eu\n' + body + '\n')
        path.chmod(0o755)

    def run_installer(self, *arguments):
        return subprocess.run(['bash', str(ROOT / 'packaging/install.sh'), *arguments],
                              env=self.env, capture_output=True, text=True, timeout=10)

    def fixture(self, checksum=None):
        name = 'FlintEye-1.2.3-linux-amd64.deb'
        payload = b'test package only'
        (self.payload / name).write_bytes(payload)
        (self.payload / 'SHA256SUMS').write_text(f'{checksum or hashlib.sha256(payload).hexdigest()}  {name}\n')

    def test_invalid_version_and_unsupported_cpu_do_not_download(self):
        result = self.run_installer('--version', '../other')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'urls').exists())
        self.command('uname', 'echo i686')
        result = self.run_installer('--version', '1.2.3')
        self.assertIn('64-bit', result.stderr)
        self.assertFalse((self.root / 'installed').exists())

    def test_bad_checksum_never_invokes_package_manager(self):
        self.fixture('0' * 64)
        result = self.run_installer('--version', '1.2.3', '--no-start')
        self.assertIn('Checksum mismatch', result.stderr)
        self.assertFalse((self.root / 'installed').exists())

    def test_macos_directory_option_never_changes_a_linux_package_destination(self):
        result = self.run_installer('--version', '1.2.3', '--install-directory', str(self.root/'apps'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('only on macOS', result.stderr)
        self.assertFalse((self.root/'urls').exists())

    def test_verified_download_uses_one_fixed_version_and_quoted_path(self):
        self.fixture()
        result = self.run_installer('--version', '1.2.3', '--no-start')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('apt-get install', (self.root / 'installed').read_text())
        urls = (self.root / 'urls').read_text().splitlines()
        self.assertEqual(len(urls), 3)
        self.assertTrue(urls[0].endswith('/SHA256SUMS'))
        self.assertEqual(urls[1], urls[2])
        self.assertTrue(all('/releases/download/v1.2.3/' in url for url in urls))

    def test_running_app_prevents_upgrade(self):
        self.command('pgrep', 'exit 0')
        result = self.run_installer('--version', '1.2.3')
        self.assertIn('Quit FlintEye', result.stderr)
        self.assertFalse((self.root / 'urls').exists())

    def test_preview_tag_downloads_numeric_installer_version(self):
        self.fixture()
        result = self.run_installer('--version', '1.2.3-preview.2', '--no-start')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('apt-get install --reinstall', (self.root / 'installed').read_text())
        urls = (self.root / 'urls').read_text().splitlines()
        self.assertTrue(all('/releases/download/v1.2.3-preview.2/' in url for url in urls))
        self.assertTrue(any(url.endswith('FlintEye-1.2.3-linux-amd64.deb') for url in urls))


if __name__ == '__main__':
    unittest.main()
