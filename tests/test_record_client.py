import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLIENT = Path(__file__).resolve().parents[1] / 'record_client.py'


class RecordClientTests(unittest.TestCase):
    def run_client(self, database, response='Example response'):
        entry = dict(timestamp='2026-12-07T00:00:00+08:00', original_text='Example',
                     revised_text='Example', improvement_notes='None', response_text=response)
        return subprocess.run([sys.executable, str(CLIENT)], input=json.dumps(entry),
                              text=True, capture_output=True,
                              env={**os.environ, 'ENGLISH_PRACTICE_DB_PATH': str(database)},
                              timeout=30)

    def test_save_retry_and_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'records.sqlite3'
            first = self.run_client(database)
            self.assertEqual(first.returncode, 0, first.stderr)
            retry = self.run_client(database)
            self.assertEqual(retry.returncode, 0, retry.stderr)
            self.assertEqual(json.loads(first.stdout), json.loads(retry.stdout))
            conflict = self.run_client(database, 'Different response')
            self.assertEqual(conflict.returncode, 1)
            self.assertIn('already identify a different record', conflict.stderr)
            self.assertNotIn('ExceptionGroup', conflict.stderr)
            self.assertEqual(conflict.stdout, '')

    def test_storage_failure_exposes_reason(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_client(directory)
            self.assertEqual(result.returncode, 1)
            self.assertIn('unable to open database file', result.stderr)
            self.assertNotIn('ExceptionGroup', result.stderr)
            self.assertEqual(result.stdout, '')
