"""New upstream and negativo17 specs are built without anything that can publish, and reach main only by a pull request."""
import os, re, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOT = "orbylis-desktop-dispatch[bot]"

FOLLOW = """#!/bin/bash
# fake follower: moves the package to the version in $NEW
dir=$(dirname "$0")/../specs/orbylis-$1
sed -i "s/^Version:.*/Version:        ${NEW:-2.0}/" "$dir/orbylis-$1.spec"
echo "* $(date +%s%N) Fri Jan 01 2027 bot - ${NEW:-2.0}" >> "$dir/orbylis-$1.spec"
"""
BUILD = """#!/bin/bash
# fake local-build.sh: "bad" does not build; records what the build could see
env > "$1/env"
if [ "$ONLY" = bad ]; then echo "FAIL bad"; else echo "OK   $ONLY"; fi
"""
SOURCES = """#!/bin/bash
# fake check-sources.sh --record <spec> <dir>: notes the version it recorded and whether it could see a token
echo "${GH_TOKEN-none} $(sed -n 's/^Version: *//p' "$2")" > "$3/sources.sha256"
"""
GH = """#!/bin/bash
echo "$*" >> "$GH_LOG"
case "$1 $2" in
  "pr list") grep -c "^pr create .*--head ${4} " "$GH_LOG" | sed 's/^0$//' ;;
  "pr create") [ -z "${NO_PRS:-}" ] ;;
  "issue list") : ;;
esac
"""


def run(args, cwd, **env):
    return subprocess.run(args, cwd=cwd, env=dict(os.environ, **env), capture_output=True, text=True, timeout=120)


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        self.tmp, self.origin, self.work, self.out = tmp, tmp / "origin.git", tmp / "work", tmp / "out"
        run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], tmp)
        run(["git", "clone", "-q", str(self.origin), str(self.work)], tmp)
        for name in ("good", "bad"):
            self.write(f"specs/orbylis-{name}/orbylis-{name}.spec", "Version:        1.0\n%changelog\n")
            self.write(f"specs/orbylis-{name}/UPSTREAM", "a/b\n")
        for script in ("follow-all.sh", "follow-lib.sh", "open-follow-prs.sh", "check-followed-edits.py"):
            if (ROOT / "scripts" / script).exists():
                self.write(f"scripts/{script}", (ROOT / "scripts" / script).read_text(), 0o755)
        self.write("scripts/follow-upstream-release.sh", FOLLOW, 0o755)
        self.write("scripts/follow-qt.sh", "#!/bin/sh\nexit 0\n", 0o755)
        self.write("scripts/local-build.sh", BUILD, 0o755)
        self.write("scripts/check-sources.sh", SOURCES, 0o755)
        self.write("qt-version", "6.0\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "import")
        self.git("push", "-q", "origin", "HEAD:main")
        (tmp / "bin").mkdir()
        (tmp / "bin" / "gh").write_text(GH)
        (tmp / "bin" / "gh").chmod(0o755)
        (tmp / "published").mkdir()
        self.log = tmp / "gh.log"
        self.log.touch()

    def write(self, name, text, mode=0o644):
        path = self.work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        path.chmod(mode)

    def git(self, *args, repo=None, author="x"):
        done = run(["git", "-c", f"user.name={author}", "-c", "user.email=x@x", *args], repo or self.work)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def env(self, **more):
        return dict(PATH=f"{self.tmp}/bin:{os.environ['PATH']}", GH_TOKEN="secret", GH_LOG=str(self.log),
                    GITHUB_SERVER_URL="https://github.example", GITHUB_REPOSITORY="o/p", GITHUB_RUN_ID="1",
                    FOLLOW_BASE="origin/main", **more)

    def build(self, **env):
        shutil.rmtree(self.out, ignore_errors=True)
        self.git("checkout", "-q", "main")
        done = run(["scripts/follow-all.sh", str(self.tmp / "published"), str(self.tmp / "build"), str(self.out)],
                   self.work, **self.env(**env))
        self.assertEqual(self.git("status", "--porcelain"), "", done.stdout + done.stderr)
        return done

    def propose(self, **env):
        self.git("checkout", "-q", "main")
        return run(["scripts/open-follow-prs.sh", str(self.out)], self.work, **self.env(**env))

    def heads(self):
        return dict(reversed(l.split()) for l in self.git("ls-remote", "--heads", "origin").splitlines())

    def calls(self, prefix):
        return [l for l in self.log.read_text().splitlines() if l.startswith(prefix)]

    def test_only_what_builds_is_offered_and_builds_see_no_token(self):
        done = self.build()
        self.assertEqual(done.returncode, 1, "a release that does not build fails the run")
        self.assertEqual(sorted(p.name for p in self.out.glob("*.patch")), ["good.patch"], done.stdout + done.stderr)
        self.assertIn("nobuild\tbad\t2.0", (self.out / "issues.tsv").read_text())
        for seen in (self.tmp / "build").glob("*/env"):
            self.assertNotIn("GH_TOKEN", seen.read_text())
        self.assertEqual(list(self.heads()), ["refs/heads/main"], "the build job pushes nothing")

    def test_one_pull_request_per_package_and_main_untouched(self):
        main = self.heads()["refs/heads/main"]
        self.build()
        done = self.propose()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.heads()["refs/heads/main"], main)
        self.assertEqual(sorted(self.heads()), ["refs/heads/follow/orbylis-good", "refs/heads/main"])
        self.assertEqual(len(self.calls("pr create")), 1)
        self.assertEqual(len(self.calls("issue create")), 1)
        # The new version's hashes are part of the proposal, recorded without the token
        self.assertEqual(self.git("show", "origin/follow/orbylis-good:specs/orbylis-good/sources.sha256"), "none 2.0\n")
        message = self.git("log", "-1", "--format=%an|%B", "origin/follow/orbylis-good")
        self.assertTrue(message.startswith(f"{BOT}|feat(good): follow upstream release 2.0"), message)
        self.assertNotIn("[skip ci]", message, "merging has to start the build")

        # The next night: the same release is neither built nor pushed again
        offered = self.heads()["refs/heads/follow/orbylis-good"]
        self.build()
        self.assertFalse((self.out / "good.patch").exists(), "built again although it is already proposed")
        self.assertEqual(self.propose().returncode, 0)
        self.assertEqual(self.heads()["refs/heads/follow/orbylis-good"], offered)
        self.assertEqual(len(self.calls("pr create")), 1)

        # A newer one updates the branch, not the request
        self.build(NEW="3.0")
        self.assertEqual(self.propose().returncode, 0)
        self.assertNotEqual(self.heads()["refs/heads/follow/orbylis-good"], offered)
        self.assertEqual(len(self.calls("pr create")), 1)

    def test_a_branch_someone_worked_on_is_left_alone(self):
        self.build()
        self.propose()
        self.git("checkout", "-q", "-B", "fixup", "origin/follow/orbylis-good")
        self.git("commit", "-q", "--allow-empty", "-m", "my fix", author="a person")
        self.git("push", "-q", "origin", "HEAD:follow/orbylis-good")
        theirs = self.heads()["refs/heads/follow/orbylis-good"]
        self.build(NEW="3.0")
        self.propose()
        self.assertEqual(self.heads()["refs/heads/follow/orbylis-good"], theirs)

    def test_a_patch_can_only_change_its_own_package(self):
        self.build()
        good = (self.out / "good.patch").read_text()
        evil = ("diff --git a/.github/workflows/x.yml b/.github/workflows/x.yml\nnew file mode 100644\n"
                "--- /dev/null\n+++ b/.github/workflows/x.yml\n@@ -0,0 +1 @@\n+on: push\n")
        link = ("diff --git a/specs/orbylis-good/link b/specs/orbylis-good/link\nnew file mode 120000\n"
                "--- /dev/null\n+++ b/specs/orbylis-good/link\n@@ -0,0 +1 @@\n+/etc/passwd\n\\ No newline at end of file\n")
        for bad in (evil, link):
            (self.out / "good.patch").write_text(good + bad)
            done = self.propose()
            self.assertNotEqual(done.returncode, 0, done.stdout)
            self.assertEqual(list(self.heads()), ["refs/heads/main"])

    def test_a_refused_pull_request_is_reported_and_retried(self):
        self.build()
        done = self.propose(NO_PRS="1")
        self.assertNotEqual(done.returncode, 0)
        self.assertTrue(any("could not open a pull request" in l for l in self.calls("issue create")))
        self.log.write_text("")
        self.build()
        self.assertEqual(self.propose().returncode, 0)
        self.assertEqual(len(self.calls("pr create")), 1)

    def test_a_squash_merged_follow_is_not_a_hand_edit(self):
        spec = "specs/orbylis-good/orbylis-good.spec"
        self.write("specs/orbylis-good/FEDORA", "package=good\n")
        self.write(spec, "Version:        1.0\nBuildRequires: gcc\n%changelog\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "import the spec")
        self.write(spec, "Version:        2.0\nBuildRequires: gcc\nBuildRequires: more\n%changelog\n")
        self.git("commit", "-qam", "feat(good): follow Fedora release 2.0 (#7)", author="github-actions[bot]")
        done = run(["scripts/check-followed-edits.py", "."], self.work)
        self.assertEqual(done.stdout, "")


class Workflow(unittest.TestCase):
    def test_the_job_that_builds_can_write_nothing(self):
        text = (ROOT / ".github/workflows/follow-upstream.yml").read_text()
        jobs = dict(re.findall(r"^  (\w+):\n((?:(?:    .*)?\n)+)", text.split("\njobs:\n")[1] + "\n", re.M))
        self.assertEqual(sorted(jobs), ["build", "propose"])
        build = jobs["build"]
        for forbidden in ("write", "secrets.", "environment:"):
            self.assertNotIn(forbidden, build)
        self.assertIn("persist-credentials: false", build)
        self.assertNotIn("local-build", jobs["propose"])
        self.assertNotIn("ORBYLIS_DEPLOY_KEY", text)
        self.assertNotRegex(text, r"git push")


if __name__ == "__main__":
    unittest.main()
