"""Write a small, version-addressed distribution manifest."""
import hashlib
import json
from pathlib import Path
import sys

FEATURES = ['http_ssl', 'http_v2', 'stream', 'stream_ssl', 'stream_ssl_preread',
            'stream_realip', 'http_geoip2', 'stream_geoip2']
arch, version, revision = sys.argv[1:]
file = Path('out/nginx-linux-' + arch + '.tar.gz')
tag = 'nginx-' + version + '-r' + revision
digest = hashlib.sha256(file.read_bytes()).hexdigest()
data = {'schema': 1, 'contract': 'nginx-static-v1', 'nginx': {
    'version': version, 'revision': int(revision), 'release': tag, 'features': FEATURES,
    'platforms': {'linux-' + arch: {'file': file.name, 'size': file.stat().st_size,
        'sha256': digest, 'url': 'https://github.com/aldington-david/nginx-builds/releases/download/' + tag + '/' + file.name}}}}
Path('out/manifest-' + arch + '.json').write_text(json.dumps(data, indent=2)+'\n')
