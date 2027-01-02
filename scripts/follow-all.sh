#!/bin/bash
# Usage: scripts/follow-all.sh <published-repo-dir> <build-dir> <out-dir>
# The follow-upstream workflow's read-only job: follows every marked package, builds what changed and writes, for each
# that builds, <out>/<name>.patch and <name>.meta (kind and version). Nothing is committed or pushed here, and the
# builds, which run upstream's code, get no token. open-follow-prs.sh turns <out> into pull requests and issues.
# A release already proposed in its branch is not built again: only its .meta is written.
# <build-dir> must be new or empty: each package is built in a directory of its own there.
# Exit status: 1 when a follow or a build failed; <out> still holds the rest.
set -uo pipefail
published=${1:?published repo dir} build=${2:?build dir} out=${3:?output dir}
cd "$(dirname "$0")/.."
. scripts/follow-lib.sh
[ -z "$(git status --porcelain)" ] || { echo "follow-all: the checkout has changes, refusing" >&2; exit 1; }
mkdir -p "$build" "$out"
: > "$out/issues.tsv"
failed=0

issue() { printf '%s\t%s\t%s\n' "$1" "$2" "${3:-}" >> "$out/issues.tsv"; } # kind name [version]
restore() { # <path>
    git reset -q HEAD -- "$1"
    git checkout -q HEAD -- "$1" 2>/dev/null || true
    git clean -fdq -- "$1"
}
offer() { # <name> <kind>: build the changed package and write its patch only if it builds
    local name=$1 kind=$2 path version
    path=$(follow_path "$name")
    [ -n "$(git status --porcelain -- "$path")" ] || return 0
    # A new version downloads new files: their hashes are part of the proposal
    if [ -f "$path/FETCH" ] || [ -f "$path/UPSTREAM" ]; then
        env -u GH_TOKEN -u GITHUB_TOKEN scripts/check-sources.sh --record "$path/orbylis-$name.spec" "$path" \
            || { issue nobuild "$name" ""; failed=1; restore "$path"; return 0; }
    fi
    git add -A -- "$path"
    if [ "$name" = qt-version ]; then
        version=$(cat qt-version)
    else
        version=$(sed -n 's/^Version:[[:space:]]*//p' "$path/orbylis-$name.spec" | head -1)
    fi
    if git fetch -q origin "$(follow_branch "$name")" 2>/dev/null && same_proposal FETCH_HEAD "$path"; then
        echo "$name $version is already proposed"
        printf '%s\n%s\n' "$kind" "$version" > "$out/$name.meta"
    elif [ "$name" = qt-version ] || build_one "$name"; then
        git diff --cached --binary HEAD -- "$path" > "$out/$name.patch"
        printf '%s\n%s\n' "$kind" "$version" > "$out/$name.meta"
    else
        issue nobuild "$name" "$version"
        failed=1
    fi
    restore "$path"
}
build_one() { # <name>
    # A copy of the published repo without the package's done marker: it is always built, never skipped as published
    local repo=${build:?}/${1:?}/repo
    mkdir -p "$repo"
    (cd "$published" && find . -mindepth 1 -maxdepth 1 ! -name ".done-$1" -exec cp -al -t "$repo" {} +)
    env -u GH_TOKEN -u GITHUB_TOKEN ONLY="$1" scripts/local-build.sh "$build/$1" < /dev/null | tee "$build/$1.log" \
        && grep -q "^OK   $1" "$build/$1.log"
}
follow_failed() { failed=1; restore "specs/orbylis-$1"; }

for marker in specs/*/UPSTREAM; do
    [ -f "$marker" ] || continue
    name=${marker%/*}; name=${name#specs/orbylis-}
    scripts/follow-upstream-release.sh "$name" || { follow_failed "$name"; continue; }
    offer "$name" upstream
done
# Packages we take from Fedora Rawhide ahead of the Fedora we ship
for marker in specs/*/RAWHIDE; do
    [ -f "$marker" ] || continue
    name=${marker%/*}; name=${name#specs/orbylis-} status=0
    scripts/follow-rawhide.sh "$name" || status=$?
    case $status in
        0) offer "$name" Rawhide ;;
        3) issue series "$name" ;;
        4) issue caughtup "$name" ;;
        *) follow_failed "$name" ;;
    esac
done
# Patched rebuilds that stay on the Fedora we ship: its updates arrive by themselves, our patches are kept
for marker in specs/*/FEDORA; do
    [ -f "$marker" ] || continue
    name=${marker%/*}; name=${name#specs/orbylis-}
    scripts/follow-fedora.sh "$name" || { follow_failed "$name"; continue; }
    offer "$name" Fedora
done
# Packages we rebuild from negativo17's GitHub specs (NVIDIA components Fedora does not ship), so that no build
# depends on negativo17.org
for marker in specs/*/NEGATIVO17; do
    [ -f "$marker" ] || continue
    name=${marker%/*}; name=${name#specs/orbylis-}
    scripts/follow-negativo17.sh "$name" || { follow_failed "$name"; continue; }
    offer "$name" negativo17
done
# Packages we build only because Fedora does not ship them yet (FEDORA-GAP): switch to Rawhide's when it arrives,
# drop ours when the Fedora we ship has it
for marker in specs/*/FEDORA-GAP; do
    [ -f "$marker" ] || continue
    name=${marker%/*}; name=${name#specs/orbylis-} status=0
    scripts/follow-fedora-gap.sh "$name" || status=$?
    case $status in
        0) offer "$name" Rawhide ;;
        4) issue gap "$name" ;;
        *) follow_failed "$name" ;;
    esac
done
# Qt's private interfaces change with every Qt: what is built against them is rebuilt for the new one
if scripts/follow-qt.sh; then offer qt-version Qt; else failed=1; fi
exit "$failed"
