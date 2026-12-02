import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SKILL = Path(__file__).resolve().parents[1]


class HerdrProjectTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.scripts = self.root / 'scripts'
        shutil.copytree(SKILL / 'scripts', self.scripts)
        self.project = self.root / 'work/demo-api'
        self.project.mkdir(parents=True)
        (self.project / 'package.json').write_text('{}')
        (self.root / 'sandbox').mkdir()
        catalog = json.loads((SKILL / 'projects.sample.json').read_text())
        catalog['workspace'] = str(self.root)
        catalog['projects'][0]['path'] = str(self.project)
        (self.root / 'projects.json').write_text(json.dumps(catalog))

    def run_helper(self, *args):
        return subprocess.check_output(
            [sys.executable, self.scripts / 'projects.py', *args], text=True
        )

    def executable(self, name, source):
        path = self.root / name
        path.write_text(source)
        path.chmod(0o755)
        return path

    def test_refresh_preserves_alias_and_category(self):
        self.run_helper('refresh')
        self.assertEqual(self.run_helper('list', '--category', 'sandbox'), '')
        match = json.loads(self.run_helper('resolve', '--category', 'work', 'demo backend'))
        self.assertEqual(match['path'], str(self.project))

    def test_launcher_reuses_tmux_session_for_existing_space(self):
        self.run_helper('refresh')
        log = self.root / 'actions.jsonl'
        app = self.executable(
            'herdr-app',
            '#!/usr/bin/env python3\n'
            'import json, os, sys\n'
            'space = {"id": "demo", "folder": os.environ["TEST_FOLDER"], '
            '"tabs": [{"name": "Codex", "terminals": []}]}\n'
            'if sys.argv[1:] == ["ls"]:\n'
            '    print(json.dumps({"spaces": [space]}))\n'
            'elif sys.argv[1] == "do":\n'
            '    action = {"command": sys.argv[2], "args": json.loads(sys.argv[3])}\n'
            '    with open(os.environ["TEST_LOG"], "a") as out:\n'
            '        out.write(json.dumps(action) + "\\n")\n'
            '    print("{}")\n'
            'elif sys.argv[1:] == ["status"]:\n'
            '    print(json.dumps({"space": "demo"}))\n'
            'else:\n'
            '    sys.exit(1)\n'
        )
        tmux = self.executable(
            'tmux',
            '#!/usr/bin/env python3\n'
            'import os\n'
            'print("shared\\t" + os.environ["TEST_FOLDER"])\n'
        )
        with patch.dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'],
                        TEST_FOLDER=str(self.project), TEST_LOG=str(log)):
            result = subprocess.check_output(
                [self.scripts / 'herdr-open', '-c', 'work', 'demo backend'], text=True
            )
        self.assertEqual(result.strip(), f'Focused {self.project}')
        actions = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(actions, [
            {
                'command': 'tab.new',
                'args': {
                    'space': 'demo', 'name': 'Tmux', 'folder': str(self.project),
                    'argv': [str(tmux), 'new-session', '-A', '-s', 'shared', '-c',
                             str(self.project)],
                    'focus': False,
                },
            },
            {'command': 'space.select', 'args': {'id': 'demo'}},
        ])

    def test_launcher_creates_tmux_session_for_new_space(self):
        self.run_helper('refresh')
        log = self.root / 'actions.jsonl'
        self.executable(
            'herdr-app',
            '#!/usr/bin/env python3\n'
            'import json, os, sys\n'
            'if sys.argv[1:] == ["ls"]:\n'
            '    print(json.dumps({"spaces": []}))\n'
            'elif sys.argv[1] == "do":\n'
            '    action = {"command": sys.argv[2], "args": json.loads(sys.argv[3])}\n'
            '    with open(os.environ["TEST_LOG"], "a") as out:\n'
            '        out.write(json.dumps(action) + "\\n")\n'
            '    print(json.dumps({"space": "demo"}) if sys.argv[2] == "space.new" else "{}")\n'
            'elif sys.argv[1:] == ["status"]:\n'
            '    print(json.dumps({"space": "demo"}))\n'
            'else:\n'
            '    sys.exit(1)\n'
        )
        tmux = self.executable(
            'tmux',
            '#!/usr/bin/env python3\n'
            'print("other\\t/somewhere-else")\n'
        )
        codex = self.executable('codex', '#!/bin/sh\nexit 0\n')
        with patch.dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'],
                        TEST_FOLDER=str(self.project), TEST_LOG=str(log)):
            result = subprocess.check_output(
                [self.scripts / 'herdr-open', '-c', 'work', 'demo backend'], text=True
            )
        self.assertEqual(result.strip(), f'Focused {self.project}')
        actions = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(actions, [
            {
                'command': 'space.new',
                'args': {
                    'name': 'demo-api', 'folder': str(self.project), 'machine': '',
                    'tab': 'Tmux',
                    'argv': [str(tmux), 'new-session', '-A', '-s', 'demo-api', '-c',
                             str(self.project)],
                },
            },
            {
                'command': 'tab.new',
                'args': {
                    'space': 'demo', 'name': 'Codex', 'folder': str(self.project),
                    'argv': [str(codex), '--cd', str(self.project)],
                },
            },
            {'command': 'space.select', 'args': {'id': 'demo'}},
        ])
