#!/bin/bash
# usage: set-support-end.sh <releases.json> <version>
# On a release branch: once the release has an end-of-life date (or Fedora has moved it), installed systems learn it
# from SUPPORT_END in os-release, so orbylis-release is rebuilt with it. Does nothing while there is no date.
set -euo pipefail
releases=${1:?releases.json} version=${2:?version}
cd "$(dirname "$0")/.."
dir=specs/orbylis-release
end=$(jq -r --arg v "$version" '.releases[] | select(.version == $v) | .eol // empty' "$releases")
[ -n "$end" ] || exit 0
[[ $end =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "set-support-end: odd date: $end" >&2; exit 1; }
! grep -qx "SUPPORT_END=$end" "$dir/os-release.in" || exit 0

sed -i "s/^SUPPORT_END=.*/SUPPORT_END=$end/" "$dir/os-release.in"
grep -qx "SUPPORT_END=$end" "$dir/os-release.in" || { echo "set-support-end: os-release.in has no SUPPORT_END" >&2; exit 1; }
# A new Release number, so that installed systems take the rebuilt package
release=$(sed -n 's/^Release:[[:space:]]*\([0-9][0-9]*\).*/\1/p' "$dir/orbylis-release.spec")
sed -i "s/^\(Release:[[:space:]]*\)$release/\1$((release + 1))/" "$dir/orbylis-release.spec"
echo "set-support-end: $version gets updates until $end"
