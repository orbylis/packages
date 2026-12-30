#!/bin/bash
# Usage: scripts/follow-qt.sh
# Writes qt-version: the Qt of the Fedora we ship, updates included. Packages built against Qt's private interfaces
# (orbylis-qt-theme) count the file among their inputs, so they are rebuilt when it changes. Needs podman.
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(podman run --rm "registry.fedoraproject.org/fedora:${FEDORA_VERSION:-45}" \
  dnf -q repoquery --latest-limit 1 --arch x86_64 --qf '%{version}-%{release}\n' qt6-qtbase)
[[ $version =~ ^[0-9][0-9.]*-[0-9A-Za-z._]+$ ]] || { echo "odd Qt version: '$version'" >&2; exit 1; }
echo "$version" > qt-version
