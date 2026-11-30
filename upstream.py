"""Schedule a candidate build for an official mainline release, once per tag."""
import json
import os
import re
import urllib.error
import urllib.request

repo = os.environ['GITHUB_REPOSITORY']
token = os.environ['GH_TOKEN']
with urllib.request.urlopen('https://nginx.org/en/download.html', timeout=30) as r:
    page = r.read(1024*1024).decode()
versions = re.findall(r'nginx-([0-9]+\.[0-9]+\.[0-9]+)\.tar\.gz', page)
version = max(versions, key=lambda value: tuple(map(int, value.split('.'))))
tag = 'nginx-' + version + '-r1'
base = 'https://api.github.com/repos/' + repo
headers = {'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json'}
try:
    urllib.request.urlopen(urllib.request.Request(base+'/releases/tags/'+tag, headers=headers), timeout=30).close()
    print('Candidate already exists: ' + tag)
except urllib.error.HTTPError as exc:
    if exc.code != 404:
        raise
    request = urllib.request.Request(base+'/actions/workflows/build.yml/dispatches',
        data=json.dumps({'ref':'main','inputs':{'version':version,'revision':'1'}}).encode(),
        headers=headers, method='POST')
    urllib.request.urlopen(request, timeout=30).close()
    print('Candidate build dispatched: ' + tag)
