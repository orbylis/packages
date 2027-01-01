# Shared by follow-all.sh and open-follow-prs.sh (sourced).
follow_branch() { # <name>
    if [ "$1" = qt-version ]; then echo follow/qt-version; else echo "follow/orbylis-$1"; fi
}
follow_path() { # <name>
    if [ "$1" = qt-version ]; then echo qt-version; else echo "specs/orbylis-$1"; fi
}
# same_proposal <ref> <path>: the index has what <ref> has under <path>, changelog entry lines aside (they carry the date)
same_proposal() {
    local f
    while read -r f; do
        cmp -s <(git show "$1:$f" 2>/dev/null | grep -v '^\* ') <(git show ":$f" 2>/dev/null | grep -v '^\* ') || return 1
    done < <(git diff --cached --name-only --no-renames "$1" -- "$2")
}
