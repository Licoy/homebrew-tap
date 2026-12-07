#!/usr/bin/env python3
"""Unit tests for scripts/update-casks.py."""

from __future__ import annotations

import importlib.util
import pathlib
import tempfile
import unittest

SCRIPT_PATH = pathlib.Path(__file__).resolve().parent / "update-casks.py"
SPEC = importlib.util.spec_from_file_location("update_casks", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
import sys
sys.modules[SPEC.name] = MOD
SPEC.loader.exec_module(MOD)


SAMPLE_MULTI_ARCH = '''cask "huncrow" do
  arch arm: "arm64", intel: "amd64"

  version "0.4.2"
  sha256 arm:   "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
         intel: "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"

  url "https://github.com/Licoy/huncrow/releases/download/v#{version}/huncrow-#{version}-#{arch}.dmg"
  name "Huncrow"
  desc "Fast, lightweight native code editor"
  homepage "https://huncrow.com/"
end
'''

SAMPLE_SINGLE_ARCH = '''cask "demo" do
  version "1.0.0"
  sha256 "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"

  url "https://github.com/Licoy/demo/releases/download/v#{version}/demo-#{version}.dmg"
  name "Demo"
end
'''


class UpdateCasksTest(unittest.TestCase):
    def test_parse_and_update_multi_arch_cask(self) -> None:
        new_arm = "1" * 64
        new_intel = "2" * 64
        with tempfile.TemporaryDirectory() as tmp:
            cask_path = pathlib.Path(tmp) / "huncrow.rb"
            cask_path.write_text(SAMPLE_MULTI_ARCH, encoding="utf-8")

            def fake_release(owner: str, repo: str, token: str | None) -> dict:
                self.assertEqual((owner, repo), ("Licoy", "huncrow"))
                return {
                    "tag_name": "v0.4.3",
                    "draft": False,
                    "prerelease": False,
                    "assets": [
                        {
                            "name": "huncrow-0.4.3-arm64.dmg",
                            "size": 1234,
                            "digest": f"sha256:{new_arm}",
                        },
                        {
                            "name": "huncrow-0.4.3-amd64.dmg",
                            "size": 5678,
                            "digest": f"sha256:{new_intel}",
                        },
                    ],
                }

            def fake_download(url: str) -> tuple[str, int]:
                if url.endswith("huncrow-0.4.3-arm64.dmg"):
                    return new_arm, 1234
                if url.endswith("huncrow-0.4.3-amd64.dmg"):
                    return new_intel, 5678
                raise AssertionError(f"unexpected url: {url}")

            result = MOD.update_single_cask(
                cask_path,
                token=None,
                dry_run=False,
                fetch_release=fake_release,
                hash_download=fake_download,
            )
            self.assertEqual(result.status, "updated")
            self.assertEqual(result.old_version, "0.4.2")
            self.assertEqual(result.new_version, "0.4.3")

            rewritten = cask_path.read_text(encoding="utf-8")
            self.assertIn('version "0.4.3"', rewritten)
            self.assertIn(f'sha256 arm:   "{new_arm}",', rewritten)
            self.assertIn(f'       intel: "{new_intel}"', rewritten)

    def test_up_to_date_does_not_download(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cask_path = pathlib.Path(tmp) / "huncrow.rb"
            cask_path.write_text(SAMPLE_MULTI_ARCH, encoding="utf-8")

            def fake_release(owner: str, repo: str, token: str | None) -> dict:
                return {"tag_name": "v0.4.2", "draft": False, "prerelease": False, "assets": []}

            def fail_download(url: str) -> tuple[str, int]:
                raise AssertionError("must not download when already up to date")

            result = MOD.update_single_cask(
                cask_path,
                token=None,
                dry_run=False,
                fetch_release=fake_release,
                hash_download=fail_download,
            )
            self.assertEqual(result.status, "up-to-date")

    def test_does_not_downgrade_when_current_is_newer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cask_path = pathlib.Path(tmp) / "huncrow.rb"
            cask_path.write_text(SAMPLE_MULTI_ARCH, encoding="utf-8")

            def fake_release(owner: str, repo: str, token: str | None) -> dict:
                return {"tag_name": "v0.4.1", "draft": False, "prerelease": False, "assets": []}

            result = MOD.update_single_cask(
                cask_path,
                token=None,
                dry_run=False,
                fetch_release=fake_release,
                hash_download=lambda _: (_ for _ in ()).throw(AssertionError("unexpected")),
            )
            self.assertEqual(result.status, "skipped")

    def test_fails_when_expected_asset_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cask_path = pathlib.Path(tmp) / "huncrow.rb"
            cask_path.write_text(SAMPLE_MULTI_ARCH, encoding="utf-8")

            def fake_release(owner: str, repo: str, token: str | None) -> dict:
                return {
                    "tag_name": "v0.4.3",
                    "draft": False,
                    "prerelease": False,
                    "assets": [{"name": "huncrow-0.4.3-arm64.dmg", "size": 100}],
                }

            with self.assertRaisesRegex(RuntimeError, "missing asset 'huncrow-0.4.3-amd64.dmg'"):
                MOD.update_single_cask(
                    cask_path,
                    token=None,
                    dry_run=False,
                    fetch_release=fake_release,
                    hash_download=lambda _: ("1" * 64, 100),
                )
            self.assertEqual(cask_path.read_text(encoding="utf-8"), SAMPLE_MULTI_ARCH)

    def test_fails_on_digest_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cask_path = pathlib.Path(tmp) / "demo.rb"
            cask_path.write_text(SAMPLE_SINGLE_ARCH, encoding="utf-8")

            def fake_release(owner: str, repo: str, token: str | None) -> dict:
                return {
                    "tag_name": "v1.1.0",
                    "draft": False,
                    "prerelease": False,
                    "assets": [
                        {
                            "name": "demo-1.1.0.dmg",
                            "size": 42,
                            "digest": "sha256:" + ("3" * 64),
                        }
                    ],
                }

            with self.assertRaisesRegex(RuntimeError, "sha256 mismatch"):
                MOD.update_single_cask(
                    cask_path,
                    token=None,
                    dry_run=False,
                    fetch_release=fake_release,
                    hash_download=lambda _: ("4" * 64, 42),
                )

    def test_dry_run_leaves_file_unchanged(self) -> None:
        new_sha = "5" * 64
        with tempfile.TemporaryDirectory() as tmp:
            cask_path = pathlib.Path(tmp) / "demo.rb"
            cask_path.write_text(SAMPLE_SINGLE_ARCH, encoding="utf-8")

            def fake_release(owner: str, repo: str, token: str | None) -> dict:
                return {
                    "tag_name": "v1.2.0",
                    "draft": False,
                    "prerelease": False,
                    "assets": [{"name": "demo-1.2.0.dmg", "size": 99}],
                }

            result = MOD.update_single_cask(
                cask_path,
                token=None,
                dry_run=True,
                fetch_release=fake_release,
                hash_download=lambda _: (new_sha, 99),
            )
            self.assertEqual(result.status, "dry-run")
            self.assertEqual(cask_path.read_text(encoding="utf-8"), SAMPLE_SINGLE_ARCH)

    def test_real_tap_casks_parse_cleanly(self) -> None:
        casks_dir = SCRIPT_PATH.parent.parent / "Casks"
        paths = sorted(casks_dir.glob("*.rb"))
        self.assertGreaterEqual(len(paths), 3)
        for path in paths:
            spec = MOD.parse_cask(path.read_text(encoding="utf-8"), path)
            self.assertEqual(spec.token, path.stem)
            MOD.parse_stable_version(spec.version)


if __name__ == "__main__":
    unittest.main()
