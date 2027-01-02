"""scripts/check-sources.sh: a downloaded source has to be the file whose hash was recorded."""
import hashlib
import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "check-sources.sh")

RPMSPEC = """#!/bin/sh
# rpmspec -P <spec>: the stand-in spec is already expanded
cat "$2"
"""
CURL = """#!/bin/sh
for url; do :; done
cat "$UPSTREAM/${url##*/}"
"""


class CheckSources(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        for d in ("bin", "pkg", "upstream", "sources"):
            os.mkdir(os.path.join(self.tmp, d))
        for name, body in (("rpmspec", RPMSPEC), ("curl", CURL)):
            path = self.write("bin/" + name, body)
            os.chmod(path, 0o755)
        self.spec = self.write("pkg/a.spec", "Name: a\nSource0: https://example.invalid/a-1.tar.gz\nSource1: a.service\n")
        self.write("upstream/a-1.tar.gz", "the release")
        self.env = dict(os.environ, PATH=os.path.join(self.tmp, "bin") + ":" + os.environ["PATH"],
                        UPSTREAM=os.path.join(self.tmp, "upstream"))

    def path(self, rel):
        return os.path.join(self.tmp, rel)

    def write(self, rel, text):
        with open(self.path(rel), "w") as f:
            f.write(text)
        return self.path(rel)

    def run_script(self, *args):
        return subprocess.run(["bash", SCRIPT, *args], env=self.env, capture_output=True, text=True)

    def record(self):
        return self.run_script("--record", self.spec, self.path("pkg"))

    def check(self, content):
        self.write("sources/a-1.tar.gz", content)
        return self.run_script(self.spec, self.path("pkg"), self.path("sources"))

    def recorded(self):
        with open(self.path("pkg/sources.sha256")) as f:
            return f.read()

    def test_record_then_check(self):
        self.assertEqual(self.record().returncode, 0)
        self.assertEqual(self.recorded(), hashlib.sha256(b"the release").hexdigest() + "  a-1.tar.gz\n")
        self.assertEqual(self.check("the release").returncode, 0)

    def test_changed_file_is_refused(self):
        self.record()
        done = self.check("something else")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("not the file whose hash was recorded", done.stderr)

    def test_unrecorded_file_is_refused(self):
        done = self.check("the release")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("no recorded hash", done.stderr)

    def test_recording_again_keeps_the_hash_of_a_file_already_recorded(self):
        # Upstream replacing a release must not be taken up by recording for an unrelated change
        self.record()
        before = self.recorded()
        self.write("upstream/a-1.tar.gz", "replaced upstream")
        self.assertEqual(self.record().returncode, 0)
        self.assertEqual(self.recorded(), before)

    def test_new_version_is_recorded_and_the_old_one_dropped(self):
        self.record()
        self.write("pkg/a.spec", "Name: a\nSource0: https://example.invalid/a-2.tar.gz\n")
        self.write("upstream/a-2.tar.gz", "the next release")
        self.assertEqual(self.record().returncode, 0)
        self.assertEqual(self.recorded(), hashlib.sha256(b"the next release").hexdigest() + "  a-2.tar.gz\n")


if __name__ == "__main__":
    unittest.main()
