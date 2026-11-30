#!/bin/sh
set -eu
apk add --no-cache build-base curl openssl-dev openssl-libs-static pcre2-dev pcre2-static \
  zlib-dev zlib-static libmaxminddb-dev libmaxminddb-static
cd /work
curl -fsSL --retry 2 --max-time 90 "https://nginx.org/download/nginx-$NGINX_VERSION.tar.gz" -o nginx.tar.gz
sha256sum nginx.tar.gz > source-checksum.txt
tar -xzf nginx.tar.gz
cd "nginx-$NGINX_VERSION"
for file in /work/patches/*.patch; do
  [ -f "$file" ] || continue
  patch -p1 < "$file"
done
./configure --prefix=/usr/local/nginx --with-ld-opt='-static -s' \
  --with-http_ssl_module --with-http_v2_module --with-stream --with-stream_ssl_module \
  --with-stream_ssl_preread_module --with-stream_realip_module --add-module=/work/geoip2
make -j2
mkdir -p /work/payload/licenses
cp objs/nginx conf/mime.types LICENSE /work/payload/
cp /work/geoip2/LICENSE /work/payload/licenses/GeoIP2
cp /recipe/licenses/* /work/payload/licenses/
cp /work/source-checksum.txt /work/payload/
apk info -vv > /work/payload/build-dependencies.txt
apk info --license > /work/payload/licenses/package-licenses.txt
# Include any license texts installed by the build dependencies.
if [ -d /usr/share/licenses ]; then cp -R /usr/share/licenses/. /work/payload/licenses/; fi
