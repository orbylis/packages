#!/bin/bash
# Usage: scripts/fetch-specs.sh <dest>
# A component with no directory under specs/ keeps its spec in its own repository (orbylis-<component>.spec at the root).
# This puts those specs, as of the tag in components.tsv, under <dest>/orbylis-<component>/ for the scripts that read
# every spec. ORBYLIS_SOURCES=<dir> takes them from clones there (orbylis-<repo>/), to try a tag that is not pushed yet.
set -euo pipefail
dest=${1:?destination directory}
here=$(cd "$(dirname "$0")/.." && pwd)
rm -rf "$dest"; mkdir -p "$dest"
while IFS=$'\t' read -r name version tag repo; do
    [ -n "$name" ] && [[ $name != \#* ]] || continue
    [ ! -d "$here/specs/orbylis-$name" ] || continue
    grep -qxF -- "$name" "$here/build-order.txt" || continue
    repo=orbylis-${repo:-$name} tag=${tag:-$version}
    mkdir -p "$dest/orbylis-$name"
    out=$dest/orbylis-$name/orbylis-$name.spec
    if [ -n "${ORBYLIS_SOURCES:-}" ] && [ -d "$ORBYLIS_SOURCES/$repo" ]; then
        git -C "$ORBYLIS_SOURCES/$repo" show "refs/tags/$tag:orbylis-$name.spec" > "$out"
    else
        curl -sfL --retry 4 --retry-delay 5 --retry-all-errors \
            "https://raw.githubusercontent.com/orbylis/$repo/refs/tags/$tag/orbylis-$name.spec" -o "$out" \
            || { echo "can't get orbylis-$name.spec from $repo at $tag" >&2; exit 1; }
    fi
done < "$here/components.tsv"
