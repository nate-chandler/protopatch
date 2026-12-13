"""protopatch against throwaway repositories: an upstream with a prototype
branch, and a protopatch clone pushing to a bare remote."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "protopatch"


def git(directory, *args, check=True):
    return subprocess.run(["git", "-C", str(directory), *args], capture_output=True, text=True,
                          check=check).stdout.strip()


def commit(directory, name, text, message):
    (Path(directory) / name).write_text(text)
    git(directory, "add", name)
    git(directory, "commit", "-q", "-m", message)
    return git(directory, "rev-parse", "HEAD")


class ProtopatchTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        os.environ.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                          GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        forbidden = self.root / "forbidden"
        forbidden.write_text("# names this repository mustn't publish\n\\bacme\\b\n"
                             "(?-i:\\b[Ww]idget\\b)\n")
        os.environ["PROTOPATCH_FORBIDDEN"] = str(forbidden)
        self.upstream = self.root / "swift"
        self.upstream.mkdir()
        git(self.upstream, "init", "-q", "-b", "main")
        git(self.upstream, "remote", "add", "origin", "https://github.com/swiftlang/swift.git")
        self.base = commit(self.upstream, "a.txt", "one\n", "base")
        git(self.upstream, "switch", "-q", "-c", "proto")
        commit(self.upstream, "a.txt", "one\ntwo\n", "first step")
        self.head = commit(self.upstream, "b.bin", "\x00\x01binary\n", "second step")
        remote = self.root / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
        self.clone = self.root / "protopatch"
        subprocess.run(["git", "clone", "-q", str(remote), str(self.clone)], check=True,
                       capture_output=True)
        commit(self.clone, "README.md", "protopatch\n", "start")
        git(self.clone, "push", "-q", "origin", "main")

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                              env={**os.environ, "PROTOPATCH_DIR": str(self.clone)})

    def export(self, *more):
        return self.run_tool("export", "demo", str(self.upstream), "proto", "--base", self.base,
                             *more)

    def test_export_writes_the_series_and_tags_each_version(self):
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        folder = self.clone / "demo" / "swift"
        self.assertEqual(sorted(p.name for p in folder.glob("*.patch")),
                         ["0001-first-step.patch", "0002-second-step.patch"])
        base = (folder / "BASE").read_text()
        self.assertIn(f"base: {self.base}", base)
        self.assertIn(f"head: {self.head}", base)
        self.assertIn("upstream: https://github.com/swiftlang/swift.git", base)
        self.assertIn(f"base-commit: {self.base}", (folder / "0001-first-step.patch").read_text())
        self.assertTrue((self.clone / "demo" / "README.md").exists())
        self.assertEqual(git(self.root / "remote.git", "tag"), "demo/swift/v1")
        # A new version replaces the series; the old one stays in history.
        git(self.upstream, "reset", "-q", "--hard", "HEAD~1")
        self.assertEqual(self.export().returncode, 0)
        self.assertEqual(len(list(folder.glob("*.patch"))), 1)
        self.assertEqual(git(self.root / "remote.git", "tag").split(),
                         ["demo/swift/v1", "demo/swift/v2"])
        self.assertIn("demo/swift v2", self.run_tool("list").stdout)

    def test_export_leaves_the_checkout_alone(self):
        (self.upstream / "a.txt").write_text("uncommitted\n")
        self.assertEqual(self.export().returncode, 0)
        self.assertEqual((self.upstream / "a.txt").read_text(), "uncommitted\n")
        self.assertEqual(git(self.upstream, "branch", "--show-current"), "proto")

    def test_apply_rebuilds_the_branch(self):
        self.export()
        other = self.root / "other"
        subprocess.run(["git", "clone", "-q", str(self.upstream), str(other)], check=True)
        result = self.run_tool("apply", "demo", str(other))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(git(other, "rev-parse", "HEAD^{tree}"),
                         git(self.upstream, "rev-parse", f"{self.head}^{{tree}}"))
        self.assertEqual(git(other, "branch", "--show-current"), "protopatch/demo")

    def test_only_the_public_upstreams_are_exported(self):
        for url in ("git@github.com:example/app.git", "https://gitlab.com/swiftlang/swift.git"):
            result = self.export("--upstream", url)
            self.assertEqual(result.returncode, 1, url)
            self.assertIn("not one of the public upstreams", result.stderr)
        self.assertFalse((self.clone / "demo").exists())
        for n, url in enumerate(("git@github.com:llvm/llvm-project.git",
                                 "https://github.com/Kitware/CMake",
                                 "https://gitlab.kitware.com/cmake/cmake.git")):
            self.assertEqual(self.export("--upstream", url, "--repo", f"r{n}").returncode, 0, url)

    def test_a_checkout_without_origin_needs_the_upstream_named(self):
        git(self.upstream, "remote", "rename", "origin", "swiftlang")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("--upstream", result.stderr)
        self.assertEqual(self.export("--upstream", "https://github.com/swiftlang/swift.git")
                         .returncode, 0)

    def test_readme_replaces_the_prototypes_readme_and_pushes(self):
        self.export()
        text = self.root / "README-demo.md"
        text.write_text("# demo\n\nA demonstration.\n")
        result = self.run_tool("readme", "demo", str(text))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(git(self.root / "remote.git", "show", "main:demo/README.md"),
                         "# demo\n\nA demonstration.")
        self.assertEqual(self.run_tool("readme", "nothing", str(text)).returncode, 1)

    def test_a_clone_changed_by_hand_is_refused(self):
        self.export()
        (self.clone / "demo" / "README.md").write_text("by hand\n")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("by hand", result.stderr)

    def test_a_push_which_loses_a_race_is_rebased_and_its_tag_moved(self):
        self.export()
        other = self.root / "other-clone"
        subprocess.run(["git", "clone", "-q", str(self.root / "remote.git"), str(other)],
                       check=True, capture_output=True)
        commit(other, "elsewhere.txt", "x\n", "elsewhere")
        git(other, "push", "-q", "origin", "main")
        # The next export's pull would see that commit; make the race happen
        # after it by pushing again from the other clone between pull and push.
        hook = self.clone / ".git" / "hooks" / "pre-push"
        hook.write_text(f"#!/bin/sh\nif [ ! -e {self.root}/raced ]; then touch {self.root}/raced; "
                        f"cd {other} && echo y > race.txt && git add race.txt && "
                        "git commit -qm race && git push -q origin main; fi\n")
        hook.chmod(0o755)
        commit(self.upstream, "c.txt", "three\n", "third step")
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        remote = self.root / "remote.git"
        self.assertEqual(git(remote, "rev-parse", "demo/swift/v2"), git(remote, "rev-parse", "main"))
        self.assertIn("race", git(remote, "log", "--format=%s", "main"))

    def test_apply_onto_rebuilds_a_stacked_series_on_the_lower_one(self):
        self.export()
        lower = git(self.upstream, "rev-parse", "HEAD")
        git(self.upstream, "switch", "-q", "-c", "upper")
        commit(self.upstream, "d.txt", "upper\n", "upper step")
        self.assertEqual(self.run_tool("export", "upper", str(self.upstream), "upper",
                                       "--base", lower).returncode, 0)
        other = self.root / "other"
        subprocess.run(["git", "clone", "-q", str(self.upstream), str(other)], check=True)
        git(other, "switch", "-q", "--detach", self.base)
        git(other, "branch", "-q", "-D", "main", "proto", "upper", check=False)
        self.assertEqual(self.run_tool("apply", "demo", str(other)).returncode, 0)
        # The lower series as rebuilt here has other hashes than the author's.
        self.assertEqual(self.run_tool("apply", "upper", str(other), "--onto",
                                       "protopatch/demo").returncode, 0)
        self.assertTrue((other / "d.txt").exists())
        self.assertEqual(git(other, "log", "--format=%s", "-1"), "upper step")

    def test_forbidden_terms_in_a_message_or_added_line_are_refused(self):
        git(self.upstream, "commit", "-q", "--amend", "-m", "second step\n\nMeasured on Acme.")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Measured on Acme.", result.stderr)
        self.assertFalse((self.clone / "demo").exists())
        git(self.upstream, "commit", "-q", "--amend", "-m", "second step")
        commit(self.upstream, "c.txt", "for acme\n", "third step")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("+for acme", result.stderr)
        self.assertEqual(self.export("--allow-line", "for acme").returncode, 0)

    def test_an_allowed_line_lets_only_that_line_through(self):
        commit(self.upstream, "c.txt", "for acme\nalso acme\n", "third step")
        result = self.export("--allow-line", "for acme", "--allow-line", "nowhere")
        self.assertEqual(result.returncode, 1)
        self.assertIn("+also acme", result.stderr)
        self.assertNotIn("+for acme", result.stderr)
        self.assertIn("'nowhere' let nothing through", result.stderr)

    def test_a_case_sensitive_pattern_lets_other_cases_through(self):
        commit(self.upstream, "c.txt", "a WIDGET counter\n", "third step")
        self.assertEqual(self.export().returncode, 0)
        commit(self.upstream, "c.txt", "the Widget app\n", "fourth step")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("+the Widget app", result.stderr)

    def test_a_removed_line_or_a_longer_word_is_not_a_match(self):
        commit(self.upstream, "a.txt", "acme\n", "third step")
        commit(self.upstream, "a.txt", "acmeville\n", "fourth step")
        self.assertEqual(self.run_tool("export", "demo", str(self.upstream), "proto", "--base",
                                       git(self.upstream, "rev-parse", "HEAD~1")).returncode, 0)

    def test_a_readme_with_a_forbidden_term_is_refused(self):
        self.export()
        text = self.root / "README-demo.md"
        text.write_text("# demo\n\nBuilt for ACME.\n")
        result = self.run_tool("readme", "demo", str(text))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Built for ACME.", result.stderr)

    def test_merges_are_refused(self):
        git(self.upstream, "switch", "-q", "-c", "side", self.base)
        commit(self.upstream, "c.txt", "side\n", "side")
        git(self.upstream, "switch", "-q", "proto")
        git(self.upstream, "merge", "-q", "--no-edit", "side")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("merge commits", result.stderr)

    def test_a_base_off_the_branch_is_refused(self):
        git(self.upstream, "switch", "-q", "-c", "elsewhere", self.base)
        other = commit(self.upstream, "d.txt", "x\n", "elsewhere")
        result = self.run_tool("export", "demo", str(self.upstream), "proto", "--base", other)
        self.assertEqual(result.returncode, 1)
        self.assertIn("not an ancestor", result.stderr)


if __name__ == "__main__":
    unittest.main()
