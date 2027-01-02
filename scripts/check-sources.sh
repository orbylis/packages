#!/bin/bash
# What a package downloads has to be what was downloaded when its version was recorded: <package dir>/sources.sha256
# holds a SHA-256 for every Source: that is a URL (scripts/local-build.sh checks it before rpmbuild).
# Usage: check-sources.sh <spec> <package dir> <sources dir>   check what was downloaded
#        check-sources.sh --record <spec> <package dir>        download them and write the file (after a version change)
#        check-sources.sh --list <spec>                        the URLs
set -euo pipefail
die() { echo "check-sources: $*" >&2; exit 1; }
urls() { # rpmspec, not spectool: the follow job runs where only rpm is installed
    local expanded
    expanded="$(rpmspec -P "$1")" || die "cannot read $1"
    awk '/^Source[0-9]*:/ && $2 ~ /^(https?|ftp):/ {print $2}' <<<"$expanded"
}
case "${1:-}" in
    --list) urls "$2"; exit ;;
    --record)
        spec=$2 dir=$3
        tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT
        all="$(urls "$spec")"
        for url in $all; do
            file="${url##*/}"
            # A file already recorded keeps its hash: upstream replacing it must fail the build, not be taken up here
            line="$(awk -v f="$file" '$2 == f' "$dir/sources.sha256" 2>/dev/null || true)"
            if [ -z "$line" ]; then
                sum="$(curl -fsSL --retry 4 "$url" | sha256sum)" || die "cannot download $url"
                line="${sum%% *}  $file"
            fi
            echo "$line" >>"$tmp"
        done
        if [ -s "$tmp" ]; then cp "$tmp" "$dir/sources.sha256"; else rm -f "$dir/sources.sha256"; fi
        exit ;;
esac
spec=$1 dir=$2 sources=$3
all="$(urls "$spec")"
for url in $all; do
    file="${url##*/}"
    line="$(awk -v f="$file" '$2 == f' "$dir/sources.sha256" 2>/dev/null || true)"
    [ -n "$line" ] || die "no recorded hash for $file: scripts/check-sources.sh --record, and look at what changed"
    (cd "$sources" && sha256sum -c --quiet <<<"$line") || die "$file is not the file whose hash was recorded"
done
