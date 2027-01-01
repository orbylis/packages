#!/bin/bash
# Usage: scripts/open-follow-prs.sh <out-dir of follow-all.sh>
# The follow-upstream workflow's second job: one branch and pull request per package, and the issues to open. It runs no
# upstream code. <out> comes from the job that did, so it is only data: every name and version is checked, and a patch
# may change nothing but its own package. Needs git (with push rights) and gh.
set -uo pipefail
out=$(cd "${1:?output dir of follow-all.sh}" && pwd)
cd "$(dirname "$0")/.."
. scripts/follow-lib.sh
bot='orbylis-desktop-dispatch[bot]'
[ -z "$(git status --porcelain)" ] || { echo "open-follow-prs: the checkout has changes, refusing" >&2; exit 1; }
base=$(git rev-parse HEAD)
start=$(git symbolic-ref -q --short HEAD || echo "$base")
trap 'git reset -q --hard; git checkout -q "$start"' EXIT
git fetch -q origin
failed=0
name_re='^[a-z0-9][a-z0-9._-]*$'
version_re='^[A-Za-z0-9._~^+-]+$'
run_url="${GITHUB_SERVER_URL:-}/${GITHUB_REPOSITORY:-}/actions/runs/${GITHUB_RUN_ID:-}"

issue() { # title body
    gh issue list --state all --search "\"$1\" in:title" --json title --jq '.[].title' | grep -qxF "$1" \
        || gh issue create --title "$1" --body "$2 Run: $run_url"
}
has_request() { # <branch> <open|all>
    [ -n "$(gh pr list --head "$1" --state "$2" --json number --jq '.[0].number')" ]
}
request() { # <branch> <title>
    gh pr create --base main --head "$1" --title "$2" \
        --body "A new release, built by [this run]($run_url). Read the change before merging: merging publishes it." && return 0
    failed=1
    issue "$2: could not open a pull request" \
        "The branch is pushed: ${GITHUB_SERVER_URL:-}/${GITHUB_REPOSITORY:-}/compare/main...$1?expand=1 (Settings > Actions > General > Allow GitHub Actions to create and approve pull requests)."
}
propose() { # <name>
    local name=$1 kind version path branch title ref
    { read -r kind; read -r version; } < "$out/$name.meta"
    [[ $name =~ $name_re && $version =~ $version_re && $kind =~ ^(upstream|Rawhide|Fedora|negativo17|Qt)$ ]] \
        || { echo "open-follow-prs: refusing odd proposal: $name" >&2; failed=1; return; }
    path=$(follow_path "$name") branch=$(follow_branch "$name")
    title="feat($name): follow $kind release $version"
    [ "$name" != qt-version ] || title="build: rebuild for Qt $version"
    ref=refs/remotes/origin/$branch
    if [ ! -f "$out/$name.patch" ]; then
        # Proposed by an earlier run; open the request if that failed then. A closed one stays closed.
        git rev-parse -q --verify "$ref" >/dev/null && ! has_request "$branch" all && request "$branch" "$title"
        return
    fi

    git reset -q --hard && git checkout -q --detach "$base" || exit 1
    git apply --index --3way "$out/$name.patch" || { echo "open-follow-prs: $name: the patch does not apply" >&2; failed=1; return; }
    local old new rest file
    while IFS=$'\t' read -r rest file; do
        read -r old new _ <<<"$rest"
        case $file in "$path" | "$path"/*) ;; *) new=outside ;; esac
        [[ $new =~ ^(100644|100755|000000)$ ]] || {
            echo "open-follow-prs: $name: refusing a patch that changes $file" >&2; failed=1; return; }
    done < <(git -c core.quotePath=true diff --cached --raw --no-renames)

    if git rev-parse -q --verify "$ref" >/dev/null; then
        if git log --format=%an "$base..$ref" | grep -vqxF "$bot"; then
            echo "open-follow-prs: $branch has someone else's commits, leaving it"; return
        fi
        if same_proposal "$ref" "$path"; then
            has_request "$branch" all || request "$branch" "$title"
            return
        fi
    fi
    git -c user.name="$bot" -c user.email=noreply@orbylis.org commit -qm "$title" || { failed=1; return; }
    git push -q -f origin "HEAD:refs/heads/$branch" || { failed=1; return; }
    if has_request "$branch" open; then gh pr edit "$branch" --title "$title" || true
    else request "$branch" "$title"; fi
}

for meta in "$out"/*.meta; do
    [ -f "$meta" ] || continue
    name=${meta##*/}
    propose "${name%.meta}"
done

while IFS=$'\t' read -r kind name version; do
    [[ $name =~ $name_re && ( -z $version || $version =~ $version_re ) ]] || { failed=1; continue; }
    case $kind in
        nobuild) issue "$name $version does not build" "The new release stays unpackaged; the previous one is still published." ;;
        series) issue "$name: Rawhide has moved past the accepted series" "Decide whether to add the new series to specs/orbylis-$name/RAWHIDE." ;;
        caughtup) issue "$name: Fedora has caught up, drop our rebuild" "Remove specs/orbylis-$name, its build-order.txt line and its use in os-image and flatpak-remote." ;;
        gap) issue "$name: Fedora has caught up, drop our package" "Remove specs/orbylis-$name and its build-order.txt line, so the Fedora package is used." ;;
        *) failed=1 ;;
    esac
done < <(cat "$out/issues.tsv" 2>/dev/null)

# A spec we take from upstream that someone edited by hand, with the edit not in its spec-overlay.diff, would lose the
# edit at the next follow. Say so, once per package. Needs the full history.
git reset -q --hard && git checkout -q "$start"
while IFS=$'\t' read -r name sha subject; do
    [ -n "$name" ] || continue
    issue "$name: a hand edit of the spec is not in spec-overlay.diff" "Commit $sha ($subject) changed specs/orbylis-$name/orbylis-$name.spec after the last follow. The next follow replaces the spec and drops that edit. Put it in specs/orbylis-$name/spec-overlay.diff (scripts/apply-spec-overlay.sh, README)."
done < <(python3 scripts/check-followed-edits.py)
exit "$failed"
