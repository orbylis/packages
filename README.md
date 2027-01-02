# packages

Custom RPM spec files, patches, branding assets and GHCR publishing for components that are not in Fedora or need patches.

## Why this repo exists
It keeps the [`os-image`](https://github.com/orbylis/os-image) `Containerfile` clean and declarative. Branding (`orbylis-release`, `orbylis-backgrounds`, `orbylis-logos`), dconf schemas and upstream patches (e.g. Epiphany PWA/codec tweaks, Pantheon integration fixes) are built as real RPMs in CI and published to GHCR instead of being compiled ad hoc during the image build.

## Layout
```text
specs/<package>/<package>.spec   spec file, patches and sources next to it
Containerfile.repo              wraps the built dnf repo as an OCI image
```

## Workflow
1. Add or edit `specs/<name>/<name>.spec` (and patches).
2. Test locally with `rpmbuild -ba` or `mock`.
3. Push. CI rebuilds the RPMs and publishes the repo image to GHCR. A package is rebuilt when its spec, patches or `components.tsv` line change, or when any of our packages it `BuildRequires` was rebuilt.
4. `os-image` installs the package from that repo image.


## Upstream policy
- **Fedora packages: upstream first.** For components Fedora ships, fix bugs in the Fedora package and carry a patch here only until it lands.
- **elementary components: downstream only.** elementary does not accept AI-assisted contributions, so we never submit our patches to them. Patches live in our repositories and are removed only when upstream makes them unnecessary.
- Every downstream patch gets a header explaining why, a link to the upstream issue/PR, and a removal condition.
- Branding and Orbylis-specific policy (presets, dconf) are the only things that stay permanently downstream.

## Taking a package from Rawhide early
When we need a newer version than the Fedora we ship (GLib 2.91 for XDG Intents), we rebuild Rawhide's source package and keep following it:

- `specs/orbylis-<name>/REBUILD` (empty) and `specs/orbylis-<name>/RAWHIDE`:
  ```text
  package=glib2
  series=2.91 2.92
  ```
  `series` is what may arrive by itself; a later series opens an issue instead.
- `scripts/follow-rawhide.sh <name>` (needs podman) downloads the source RPM, checks Fedora's signature and replaces the spec and sources with an `.orbylis1` release. Our own `orbylis-*.patch` files (changes we ship) and `build-*.patch` files (only to get through our build) are kept and applied. It never downgrades.
- The daily `follow-upstream` workflow runs it, builds the result and opens a pull request only if it builds (see below). It opens an issue when stable Fedora catches up and the rebuild can be dropped.
- Add the package to `build-order.txt` before anything that builds against it, and upgrade it explicitly in `os-image` and `flatpak-remote`.

A package whose sources are downloaded at build time (`FETCH` or `UPSTREAM`) records their SHA-256 in `specs/orbylis-<name>/sources.sha256`, and the build stops when a file is not the recorded one or has no record. The followers add the hashes of a new version to their pull request; after changing a version by hand, run `scripts/check-sources.sh --record specs/orbylis-<name>/orbylis-<name>.spec specs/orbylis-<name>` (needs `rpmspec` and `curl`). A file that is already recorded keeps its hash, so a release replaced upstream fails the build: delete its line only after finding out why.

## How a followed release reaches users

`follow-upstream` has two jobs. **build** can only read (no signing key, no deploy key, and the builds get no token): `scripts/follow-all.sh` follows every marked package, builds what changed and saves a patch per package that builds. **propose** runs no upstream code: `scripts/open-follow-prs.sh` checks that each patch changes only its own package, pushes it to `follow/orbylis-<name>` and opens one pull request per package. Merging it starts the build that signs and publishes. A newer release updates the open request; a closed one is not reopened for the same release; a branch someone else committed to is left alone. Opening the requests needs *Settings > Actions > General > Allow GitHub Actions to create and approve pull requests*.

## Following the Fedora we ship
Changes to a followed **spec** itself (not to the sources) go in `specs/orbylis-<name>/spec-overlay.diff`, a unified diff of the upstream spec against the spec we want (`--- a/spec`, `+++ b/spec`; make it with `diff -u upstream.spec ours.spec`, with no changes to `Release` or the changelog). The Rawhide, Fedora and negativo17 followers fetch the new upstream spec and run `scripts/apply-spec-overlay.sh` on it before anything else, so a follow keeps working and our changes stay. The diff has to apply exactly: when upstream changes the lines around ours, the follower stops with the package untouched, the `follow-upstream` job fails, and the overlay is updated by hand. Example: `orbylis-cuda-nvml` (no `Requires` on a `cuda-nvml` runtime package we do not build). Never edit a followed spec directly; the next follow overwrites it. `scripts/check-followed-edits.py` catches the mistake: before each follow it lists the followed specs that were edited by hand since the bot's last follow without a change to their overlay, and the job opens one issue per package.

A patched rebuild that should stay on the current Fedora release (not run ahead like the Rawhide ones) has `specs/orbylis-<name>/FEDORA` (`package=<source package>`, optionally `series=`) next to its `REBUILD` and `orbylis-*.patch` files. `scripts/follow-fedora.sh <name>` takes the source package of the Fedora release we ship (`FEDORA_VERSION`, default 45, updates included), checks its signature and replaces the spec and sources, keeping our patches; the daily `follow-upstream` workflow builds the result and opens a pull request only if it builds (an issue is opened when it doesn't, so a patch that no longer applies shows up). Drop the rebuild when Fedora carries the change itself. Example: `orbylis-accountsservice`.

Every patched rebuild of a Fedora 45 package is marked this way. `FEDORA-FILES` lists what the last source package
brought (the follower writes it): only those files are replaced, so our own patches and sources can have any name. A
rebuild raised above Fedora's version (`0.1.10^really0.1.9`) is compared by the version after `^really`; a new upstream
version then needs its overlay redone by hand.

## Packages Fedora does not ship yet
A package we build only because Fedora lacks it (the Rust crates `rust-rtrb`, `rust-ogg` and `rust-lewton` that Myna needs, and the `passkey` lane: `rust-libwebauthn` and what it depends on) carries `specs/orbylis-<name>/REBUILD` and `specs/orbylis-<name>/FEDORA-GAP` (`package=<Fedora source package>`). Python and Rust dependencies are always packaged this way (`rust2rpm`, `pyproject-rpm-macros`), never taken from PyPI or crates.io at build or run time.

- `scripts/follow-fedora-gap.sh <name>` runs daily in `follow-upstream`. If the Fedora we ship has the package at our version or newer it exits 4 and the workflow opens an issue to drop our spec (`os-image/ci/check-rebuilds.sh` also fails the image build). If only Rawhide has it, `FEDORA-GAP` is replaced by a `RAWHIDE` marker and `follow-rawhide.sh` takes over the spec; if that does not build, nothing changes.

## Packages built against Qt's private interfaces
`orbylis-qt-theme` (spec in its repository) uses private parts of Qt, which change with every Qt release. `qt-version`
records the Qt of the Fedora we ship; `scripts/follow-qt.sh`, run daily by `follow-upstream`, updates it, and the
change rebuilds the package (`plan.py` and `local-build.sh` count the file among its inputs).

## Components from elementary OS
Fedora 45 does not ship Pantheon, so we took the needed elementary repos, have heavily modified them, maintain them as `orbylis/orbylis-<name>` and package them here. See [COMPONENTS.md](COMPONENTS.md).

- `scripts/record-upstream-bases.sh` writes `upstream-bases.tsv`: the upstream commit each of our tags is based on, for auditing what upstream state ships.
- `scripts/gen-specs.py` generates skeleton specs for components that have none yet (it skips existing specs, which carry hand edits; `--force` regenerates all) from `components.tsv` and `meson-cache/deps.json`. Hand-written fixes belong in its `EXTRA`, `MESON_OPTS` and `NODEBUG` tables.
- `scripts/local-build.sh [outdir]` builds every spec in `build-order.txt` inside a Fedora 45 container, chaining a local repo. Logs land in `outdir/logs`.
- Tag policy: tag our repositories at upstream releases (`<version>`), or `<version>-orbylis.N` when we build from upstream `main` or carry a patch. Downstream patches live on `orbylis/*` branches and are never sent to elementary (see above); they are dropped once upstream no longer needs them.
- Versioning: every component we build is Orbylis Desktop 27.0. Our repositories are tagged `27.0-<N>` (N = the Nth Orbylis revision), the spec has `Version: 27.0`, `Release: <N>`, and keeps the upstream release in `%global upstream_version` and in `components.tsv`/`upstream-bases.tsv`. Library ABI series (`granite`, `granite6`, `granite7`, `pantheon-wayland`) keep their upstream versions. Stay binary compatible with elementary where possible: a library keeps elementary's name and version, and when elementary changes a version (Granite 9 is `libgranite-9.so.0`) we follow it, and the packages built against it rebuild. Where upstream takes a version from `meson.project_version()` and ours is `27.0`, it is pinned to elementary's. `scripts/bump-specs.py` moves the specs to a new `27.x` release; `scripts/follow-component-tag.sh` (run by the Build RPMs workflow) moves every component to its repository's newest `27.0-<N>` tag whose commit passed that repository's tests; `pantheon-wayland` is bumped by hand.

## Specs kept in component repositories
A component with no directory under `specs/` keeps `orbylis-<name>.spec` at the root of its repository (Granite: one per branch); `scripts/move-spec.py` moves one there and `scripts/lint-specs.py` checks them in CI. `components.tsv` pins the tag. `local-build.sh` clones it with its history, sets the release to the number of the tag (the spec's `%autorelease` line is replaced) and lets `rpmautospec` write the changelog (`%autochangelog`, older entries in the `changelog` file beside the spec), and builds from a `git archive` named `%{name}-%{version}.tar.gz`. `scripts/fetch-specs.sh` puts those specs where the other scripts can read them; `ORBYLIS_SOURCES=<dir of clones>` tries a tag that is not pushed. Such a spec takes no patches and no build-time edits: change the source.

Standing deviations from the Fedora guidelines: our own components are `Version: 27.0`, and elementary-derived metadata is rebranded in the source.
- App IDs are `org.orbylis.<name>` (D-Bus names, desktop files, icons, resource paths, polkit actions). GSettings schema IDs, `org.pantheon.*` and the `io_elementary_pantheon_*` protocol names keep their upstream names. `scripts/rename-ids.py --check` (wrapper `scripts/check-ids.sh`) fails when an old app ID shows up in a source tree.

## Publishing (GitHub Packages / GHCR)
GitHub Packages has no RPM registry, so CI publishes the built dnf repository as an OCI image: `ghcr.io/orbylis/orbylis-repo` (`/repo` inside the image). `.github/workflows/build-rpms.yml` builds every spec in `build-order.txt` with `scripts/local-build.sh`, runs `createrepo_c`, and pushes `Containerfile.repo`.

`os-image` consumes it at build time (`RUN --mount=type=bind,from=...`), so the final OS image carries no extra repo. After the first push, set the `orbylis-repo` package visibility to **public** so other builds can pull it.

Local run: `scripts/local-build.sh ./rpmout`, then `cp -r rpmout/repo repo && podman build -f Containerfile.repo -t localhost/orbylis-repo .`.

## How CI builds the packages: lanes
`.github/workflows/build-rpms.yml` is generated (`scripts/gen-workflow.py`) from `lanes.tsv`: a **lane** is a job, every package in it is a **step**, and a lane's `needs` name the lanes whose RPMs its packages build against. Independent lanes build in parallel. So the Actions page shows which lane and which package is building, and a failing package fails only its lane and the lanes that need it. `scripts/lint-lanes.py` (run first in every build) checks that every package is in exactly one lane, that lanes form a DAG, and that no package builds against a package in a lane it does not need (`lanes.deps`, refreshed with `scripts/gen-lane-deps.sh <repo-dir>` when a spec gains a `BuildRequires` on one of our packages). It also fails if `build-rpms.yml` is out of date: edit `lanes.tsv`, run `scripts/gen-workflow.py`, commit both. A new package goes into `build-order.txt` and a lane.

**One container per lane.** A lane's packages all build in the same container (`REUSE` in `local-build.sh`), so the build dependencies installed for one package are still there for the next. The catch: a `BuildRequires` missing from a spec goes unnoticed in CI if an earlier package of the lane installed it, and only shows on a build that starts elsewhere (a one-package change, a reordered lane). `scripts/local-build.sh` reuses one container too; to check a spec on its own, run `ONLY="<package>" scripts/local-build.sh <outdir>`. A build that fails in a used container is tried once more in a fresh one, with a warning if that passes.

The apps are spread over three lanes that build side by side: `apps`, `panels` (the wingpanel indicators) and `settings-plugs` (the System Settings pages).

**Resuming.** Each lane saves its finished RPMs (and the hash markers that make `local-build.sh` skip them) to the Actions cache when it ends, **also after a failure, a cancel or a timeout**, and after the slow packages (`CHECKPOINT` in `gen-workflow.py`). The next run starts from there, so a rerun, a new push or "Re-run failed jobs" only builds what is missing. Only the newest saved state of a lane is kept. To start a lane over, run the workflow with `clean` = the lane name (or `all`).

**Skipping unchanged packages.** The `plan` job hashes every package's inputs (its spec directory as `local-build.sh` hashes it, its `components.tsv` row, and the hashes of the packages it builds against from `lanes.deps`, so a changed library rebuilds its dependents) with `scripts/plan.py`, and compares them with what the previous build recorded (a few KB per lane, cache `marks-<lane>-`). A lane gets no step at all for an unchanged package, so a one-package change does not pay several seconds for every other package. Each lane first checks that it really holds the result (`lane.sh verify`: the recorded hash and the done marker), so an evicted cache only costs a build, never a missing package; `local-build.sh` stays the authority for every step that does run. A lane that built nothing saves no state. The first build after a change to this mechanism has no record and runs every step once; `clean` also skips nothing.

**Starting a build by hand** (Actions, Build RPMs, Run workflow, or `gh workflow run build-rpms.yml -f lanes="speech"`): `lanes` builds only those lanes and the lanes they need and publishes nothing. A build of any branch other than `main` publishes nothing either.

**Building the OpenVINO lane on the maintainer's desktop.** OpenVINO needs about an hour on 24 cores and many hours on a 4-core hosted runner. Run the workflow by hand with `desktop` ticked and the lane runs on a self-hosted runner labelled `orbylis-desktop` instead of a GitHub one. It is opt-in and for one account only: the job selects that runner only for a `workflow_dispatch` started by `jhaygood86` (re-runs by anyone else fall back to GitHub's runner), so pushes, pull requests, dispatches from the other repos and everyone else use GitHub's runners. Setting the runner up is up to the maintainer; it is code from this repository running on their machine, so:
- register it as an **ephemeral** runner (`./config.sh --ephemeral --labels orbylis-desktop --unattended ...`) under a dedicated unprivileged account that runs rootless podman, and start it only while a build is wanted;
- put it in an **organization runner group** restricted to this repository and to the workflow `orbylis/packages/.github/workflows/build-rpms.yml@refs/heads/main`, so that nobody with write access can aim their own workflow or branch at it (a label alone does not stop that);
- keep "Require approval for all outside collaborators" on for workflows.
