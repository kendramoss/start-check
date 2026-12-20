"""Runs start-check on small made-up projects, with a pretend `forge`. No network needed except for one dead link."""
import os, subprocess, tempfile, unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "start-check"


class Check(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)
        self.p = self.t / "proj"
        self.env = {**os.environ, "XDG_CACHE_HOME": str(self.t / "cache"), "PATH": f"{self.t}/bin:{os.environ['PATH']}",
                    **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        (self.t / "bin").mkdir()
        self.sh("git init -q --bare origin.git && git init -q -b main proj && git -C proj remote add origin ../origin.git", self.t)
        self.write("README.md", "# Project\n")
        self.push()

    def sh(self, cmd, cwd=None):
        subprocess.run(cmd, shell=True, check=True, cwd=cwd or self.p, env=self.env, capture_output=True)

    def write(self, name, text):
        f = self.p / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)

    def push(self):
        self.sh("git add -A -f && git commit -qm x && git push -qu origin HEAD")

    def forge(self, lint_exit=0, deploys="[]"):
        f = self.t / "bin/forge"
        f.write_text(f"#!/bin/sh\n[ \"$1\" = lint ] && {{ echo 'X 3 issues (2 errors, 1 warning)'; exit {lint_exit}; }}\necho '{deploys}'\n")
        f.chmod(0o755)
        self.write("manifest.yml", "app:\n  id: ari:cloud:ecosystem::app/1\n")

    def check(self, *args):
        r = subprocess.run([TOOL, str(self.p), *args], env=self.env, text=True, capture_output=True)
        self.assertEqual(r.stderr, "")
        self.assertNotIn("itself broke", r.stdout)
        return r.returncode, r.stdout

    def test_clean(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("All good.", out)

    def test_passing_tests_and_wrong_count(self):
        self.write("package.json", '{"scripts":{"test":"node --test"}}')
        self.write("a.test.js", "require('node:test')('works', () => {})")
        self.write("README.md", "**12 automated tests**, 13 `node:test` cases\n")
        self.push()
        code, out = self.check()
        self.assertRegex(out, r"✓ Tests +1 pass")
        self.assertRegex(out, r"✗ Test count +README says 12, 13.*but 1 pass")
        self.assertEqual(code, 1)

    def test_failing_test_is_named(self):
        self.write("package.json", '{"scripts":{"test":"node --test"}}')
        self.write("a.test.js", "require('node:test')('adds up', () => { throw 1 })")
        self.push()
        self.assertRegex(self.check()[1], r"✗ Tests +failing: adds up")

    def test_unsaved_work(self):
        self.write("new.txt", "x")
        self.sh("git commit -q --allow-empty -m y")
        out = self.check()[1]
        self.assertIn("1 changed file not committed (new.txt)", out)
        self.assertIn("1 commit on main not pushed", out)

    def test_branches(self):
        self.sh("git switch -qc develop")
        self.write("docs/a.md", "x")
        self.push()
        self.assertRegex(self.check()[1], r"✓ Branches .*only 1 doc")
        self.write("app.js", "x")
        self.push()
        self.assertRegex(self.check()[1], r"! Branches +1 app file differ")

    def test_secrets(self):
        self.write(".env", "A=1")
        self.write("k.txt", "ghp_" + "a" * 36)
        self.push()
        out = self.check()[1]
        self.assertRegex(out, r"✗ Secrets .*\.env, k\.txt")
        self.assertNotIn("ghp_", out)

    def test_forge(self):
        self.forge(1, '[{"createdAt":"2020-01-01T00:00:00.000Z","status":"Success"}]')
        self.push()
        out = self.check()[1]
        self.assertRegex(out, r"✗ Forge lint +2 errors, 1 warnings")
        self.assertRegex(out, r"✗ Production .*main has 1 newer app change")
        self.forge(0, '[{"createdAt":"2099-01-01T00:00:00.000Z","status":"Success"}]')
        self.assertRegex(self.check()[1], r"✓ Production")
        self.forge(0, '[{"createdAt":"2099-01-01T00:00:00.000Z","status":"Failed"},{"createdAt":"2020-01-01T00:00:00.000Z","status":"Success"}]')
        self.assertRegex(self.check()[1], r"✗ Production +the newest deploy ended as Failed")
        self.forge(0, "not logged in")
        self.assertRegex(self.check()[1], r"! Production +couldn't ask Forge")

    def test_readme(self):
        self.write("README.md", "[a](gone.md) coming soon https://no-such-site.invalid/\n")
        self.push()
        out = self.check()[1]
        self.assertRegex(out, r"✗ README +links to missing files: gone.md; README on main still says: coming soon")
        self.assertRegex(out, r"✗ Links +dead: https://no-such-site.invalid/")


if __name__ == "__main__":
    unittest.main()
