# Portable Nginx builds

Official Nginx with built-in HTTP/stream GeoIP2, built as a static Linux executable
for AMD64 and ARM64. Build recipes, source pins and any compatibility patches are
public. Application configuration is supplied by the operator.

## Download

The latest validated release provides `manifest.json`, `SHA256SUMS`,
`nginx-linux-amd64.tar.gz` and `nginx-linux-arm64.tar.gz`.

Archives contain the executable, `mime.types`, source/build metadata and licenses.
They carry no default service, site configuration, certificates or database.

## Build and validate

`sh build.sh amd64 1.31.10 2` uses Docker and the source pin in `sources.json`.
CI compiles both architectures and publishes a **prerelease candidate**. Runtime
checks are run separately on an isolated Linux host. Promote that candidate to a
normal latest release after validation. Scheduled upstream discovery creates
candidates, leaving the validated latest release unchanged.

Build revision `r2` can distribute dependency or compatibility fixes while the
Nginx version stays the same. Optional `patches/*.patch` apply to official Nginx
before compilation. The initial recipe needs no Nginx core patches.

Built-in features: HTTP TLS/HTTP2, stream TCP/UDP, stream TLS, SNI preread,
stream realip/PROXY protocol, and HTTP/stream GeoIP2. The generic compile prefix
is `/usr/local/nginx`; callers supply `-p`, `-c` and optionally `-e` explicitly.

`manifest.json` schema 1 uses the `nginx-static-v1` contract. It names a fixed
release tag, architecture-specific filenames/URLs, SHA-256 and compressed size.
Consumers resolve latest once and then use those versioned download URLs.
