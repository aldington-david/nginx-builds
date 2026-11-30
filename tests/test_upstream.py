import io
import json
import os
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request


class UpstreamTests(unittest.TestCase):
    def check(self, missing):
        requests = []
        def opened(request, **kwargs):
            if not isinstance(request, urllib.request.Request) or request.get_header('User-agent') != 'nginx-builds-ci':
                raise urllib.error.HTTPError('https://nginx.org/en/download.html', 403, 'client denied', {}, io.BytesIO())
            requests.append(request)
            if request.full_url == 'https://nginx.org/en/download.html':
                self.assertIsNone(request.get_header('Authorization'))
                return io.BytesIO(b'<a href="nginx-1.31.10.tar.gz">source</a>')
            self.assertEqual(request.get_header('Authorization'), 'Bearer synthetic-token')
            if request.get_method() == 'POST':
                self.assertEqual(json.loads(request.data), {'ref': 'main', 'inputs': {'version': '1.31.10', 'revision': '1'}})
            elif missing:
                raise urllib.error.HTTPError(request.full_url, 404, 'not found', {}, io.BytesIO())
            return io.BytesIO()
        with patch.dict(os.environ, {'GITHUB_REPOSITORY': 'example/nginx-builds', 'GH_TOKEN': 'synthetic-token'}), \
                patch.object(urllib.request, 'urlopen', side_effect=opened), patch('builtins.print'):
            runpy.run_path(str(Path(__file__).resolve().parents[1] / 'upstream.py'), run_name='__main__')
        self.assertEqual(len(requests), 3 if missing else 2)

    def test_existing_release_remains_a_read_only_check(self):
        self.check(False)

    def test_missing_release_keeps_the_existing_dispatch_contract(self):
        self.check(True)
