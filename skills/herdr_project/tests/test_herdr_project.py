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

    def test_refresh_preserves_alias_and_category(self):
        self.run_helper('refresh')
        self.assertEqual(self.run_helper('list', '--category', 'sandbox'), '')
        match = json.loads(self.run_helper('resolve', '--category', 'work', 'demo backend'))
        self.assertEqual(match['path'], str(self.project))

    def test_launcher_focuses_existing_space_by_folder(self):
        self.run_helper('refresh')
        app = self.root / 'herdr-app'
        app.write_text(
            '#!/usr/bin/env python3\n'
            'import json, os, sys\n'
            'space = {"id": "demo", "folder": os.environ["TEST_FOLDER"], "tabs": []}\n'
            'if sys.argv[1:] == ["ls"]:\n'
            '    print(json.dumps({"spaces": [space]}))\n'
            'elif sys.argv[1:3] == ["do", "space.select"] and json.loads(sys.argv[3]) == {"id": "demo"}:\n'
            '    print("{}")\n'
            'elif sys.argv[1:] == ["status"]:\n'
            '    print(json.dumps({"space": "demo"}))\n'
            'else:\n'
            '    sys.exit(1)\n'
        )
        app.chmod(0o755)
        with patch.dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'],
                        TEST_FOLDER=str(self.project)):
            result = subprocess.check_output(
                [self.scripts / 'herdr-open', '-c', 'work', 'demo backend'], text=True
            )
        self.assertEqual(result.strip(), f'Focused {self.project}')
