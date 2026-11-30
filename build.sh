#!/bin/sh
set -eu
arch=${1:?amd64 or arm64}
version=${2:?Nginx version}
revision=${3:-1}
case "$arch" in amd64|arm64) ;; *) exit 2 ;; esac
python3 - "$version" "$revision" <<'PY'
import re, sys
assert re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', sys.argv[1])
assert re.fullmatch(r'[1-9][0-9]*', sys.argv[2])
PY
root=$PWD
work="$root/.work-$arch"
mkdir -p "$work/payload" "$root/out"
geo_repo=$(python3 -c 'import json; print(json.load(open("sources.json"))["geoip2_repository"])')
geo_commit=$(python3 -c 'import json; print(json.load(open("sources.json"))["geoip2_commit"])')
alpine=$(python3 -c 'import json; print(json.load(open("sources.json"))["alpine"])')
git clone -q --no-checkout "https://github.com/$geo_repo.git" "$work/geoip2"
git -C "$work/geoip2" checkout -q "$geo_commit"
[ "$(git -C "$work/geoip2" rev-parse HEAD)" = "$geo_commit" ]
mkdir -p "$work/patches"
if [ -d patches ]; then cp patches/*.patch "$work/patches/"; fi
docker run --rm --platform "linux/$arch" -e NGINX_VERSION="$version" \
  -v "$work:/work" -v "$root/static.sh:/recipe/static.sh:ro" \
  -v "$root/licenses:/recipe/licenses:ro" \
  "alpine:$alpine" sh /recipe/static.sh
python3 - "$work/payload/source.json" "$version" "$revision" "$geo_commit" <<'PY'
import json, pathlib, sys
pathlib.Path(sys.argv[1]).write_text(json.dumps({
    'nginx': sys.argv[2], 'revision': int(sys.argv[3]),
    'geoip2_commit': sys.argv[4], 'contract': 'nginx-static-v1'}, indent=2)+'\n')
PY
tar -czf "out/nginx-linux-$arch.tar.gz" -C "$work/payload" .
python3 release.py "$arch" "$version" "$revision"
