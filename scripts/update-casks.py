#!/usr/bin/env python3
"""Check GitHub Releases for all casks in this tap and update version + sha256."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable

TOKEN_RE = re.compile(r'^cask\s+"([^"]+)"\s+do\s*$', re.MULTILINE)
ARCH_RE = re.compile(
    r'^\s*arch\s+arm:\s*"([^"]+)",\s*intel:\s*"([^"]+)"\s*$',
    re.MULTILINE,
)
VERSION_RE = re.compile(r'^(\s*version\s+")([^"]+)("\s*)$', re.MULTILINE)
SHA256_SINGLE_RE = re.compile(r'^(\s*sha256\s+")([0-9a-f]{64})("\s*)$', re.MULTILINE)
SHA256_ARM_INTEL_RE = re.compile(
    r'^(\s*sha256\s+arm:\s*")([0-9a-f]{64})(",\s*\n\s*intel:\s*")([0-9a-f]{64})("\s*)$',
    re.MULTILINE,
)
GITHUB_URL_RE = re.compile(
    r'^\s*url\s+"https://github\.com/([^/\s"]+)/([^/\s"]+)/releases/download/([^/\s"]+)/([^/\s"]+)"',
    re.MULTILINE,
)
STABLE_VERSION_RE = re.compile(r"^(0|[1-9]\d*)(?:\.(0|[1-9]\d*))+$")
SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class CaskSpec:
    path: pathlib.Path
    token: str
    version: str
    owner: str
    repo: str
    tag_template: str
    asset_template: str
    arches: dict[str, str] | None
    sha256s: dict[str, str]


@dataclass(frozen=True)
class UpdateResult:
    token: str
    path: str
    status: str  # "up-to-date" | "updated" | "dry-run" | "skipped" | "error"
    old_version: str
    new_version: str | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "token": self.token,
            "path": self.path,
            "status": self.status,
            "old_version": self.old_version,
            "new_version": self.new_version,
            "error": self.error,
        }


def parse_cask(text: str, path: pathlib.Path) -> CaskSpec:
    token_match = TOKEN_RE.search(text)
    if not token_match:
        raise ValueError(f"{path}: missing cask token declaration")
    token = token_match.group(1)

    version_match = VERSION_RE.search(text)
    if not version_match:
        raise ValueError(f"{path}: missing version stanza")
    version = version_match.group(2)

    url_match = GITHUB_URL_RE.search(text)
    if not url_match:
        raise ValueError(f"{path}: url stanza is not a GitHub releases download URL")
    owner, repo, tag_template, asset_template = url_match.groups()
    if "#{version}" not in tag_template:
        raise ValueError(f"{path}: release tag template must contain #{{version}}: {tag_template}")

    arch_match = ARCH_RE.search(text)
    if arch_match:
        arches: dict[str, str] | None = {
            "arm": arch_match.group(1),
            "intel": arch_match.group(2),
        }
        if "#{arch}" not in asset_template:
            raise ValueError(f"{path}: multi-arch cask url must contain #{{arch}}: {asset_template}")
        sha_match = SHA256_ARM_INTEL_RE.search(text)
        if not sha_match:
            raise ValueError(f"{path}: missing arm/intel sha256 stanza")
        sha256s = {"arm": sha_match.group(2), "intel": sha_match.group(4)}
    else:
        arches = None
        if "#{arch}" in asset_template:
            raise ValueError(f"{path}: url references #{{arch}} without an arch stanza")
        sha_match = SHA256_SINGLE_RE.search(text)
        if not sha_match:
            raise ValueError(f"{path}: missing single sha256 stanza")
        sha256s = {"default": sha_match.group(2)}

    return CaskSpec(
        path=path,
        token=token,
        version=version,
        owner=owner,
        repo=repo,
        tag_template=tag_template,
        asset_template=asset_template,
        arches=arches,
        sha256s=sha256s,
    )


def parse_stable_version(version: str) -> tuple[int, ...]:
    if not STABLE_VERSION_RE.fullmatch(version):
        raise ValueError(f"unsupported non-stable version format: {version!r}")
    return tuple(int(part) for part in version.split("."))


def extract_version_from_tag(tag_name: str, tag_template: str) -> str:
    prefix, sep, suffix = tag_template.partition("#{version}")
    if not sep:
        raise ValueError(f"tag template missing #{{version}}: {tag_template!r}")
    pattern = f"^{re.escape(prefix)}(?P<version>.+?){re.escape(suffix)}$"
    match = re.fullmatch(pattern, tag_name)
    if not match:
        raise ValueError(f"release tag {tag_name!r} does not match template {tag_template!r}")
    return match.group("version")


def expected_assets(spec: CaskSpec, version: str) -> dict[str, tuple[str, str]]:
    tag = spec.tag_template.replace("#{version}", version)
    base = f"https://github.com/{spec.owner}/{spec.repo}/releases/download/{tag}"
    out: dict[str, tuple[str, str]] = {}
    if spec.arches is not None:
        for key, arch_val in spec.arches.items():
            name = spec.asset_template.replace("#{version}", version).replace("#{arch}", arch_val)
            out[key] = (name, f"{base}/{name}")
    else:
        name = spec.asset_template.replace("#{version}", version)
        out["default"] = (name, f"{base}/{name}")
    return out


def render_updated_cask(
    text: str,
    spec: CaskSpec,
    new_version: str,
    new_shas: dict[str, str],
) -> str:
    for key, sha in new_shas.items():
        if not SHA256_HEX_RE.fullmatch(sha):
            raise ValueError(f"{spec.token}: invalid sha256 for {key}: {sha!r}")

    updated, count = VERSION_RE.subn(rf"\g<1>{new_version}\g<3>", text, count=1)
    if count != 1:
        raise ValueError(f"{spec.path}: failed to update version stanza")

    if spec.arches is not None:
        arm_sha = new_shas["arm"]
        intel_sha = new_shas["intel"]
        updated, count = SHA256_ARM_INTEL_RE.subn(
            rf"\g<1>{arm_sha}\g<3>{intel_sha}\g<5>",
            updated,
            count=1,
        )
    else:
        default_sha = new_shas["default"]
        updated, count = SHA256_SINGLE_RE.subn(rf"\g<1>{default_sha}\g<3>", updated, count=1)

    if count != 1:
        raise ValueError(f"{spec.path}: failed to update sha256 stanza")

    reparsed = parse_cask(updated, spec.path)
    if reparsed.version != new_version or reparsed.sha256s != new_shas:
        raise ValueError(f"{spec.path}: verification after rewrite failed")

    return updated


def github_headers(token: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "licoy-homebrew-tap-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def fetch_latest_release(owner: str, repo: str, token: str | None, timeout: int = 30) -> dict[str, Any]:
    url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    req = urllib.request.Request(url, headers=github_headers(token))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"GitHub API {exc.code} for {owner}/{repo}: {body[:200]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error querying {owner}/{repo}: {exc.reason}") from exc


def download_and_sha256(url: str, timeout: int = 180) -> tuple[str, int]:
    req = urllib.request.Request(url, headers={"User-Agent": "licoy-homebrew-tap-updater"})
    digest = hashlib.sha256()
    total = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            while True:
                chunk = resp.read(64 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
                total += len(chunk)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} downloading {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error downloading {url}: {exc.reason}") from exc
    if total == 0:
        raise RuntimeError(f"Downloaded empty asset from {url}")
    return digest.hexdigest(), total


def atomic_write(path: pathlib.Path, content: str) -> None:
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def update_single_cask(
    path: pathlib.Path,
    *,
    token: str | None,
    dry_run: bool,
    fetch_release: Callable[[str, str, str | None], dict[str, Any]] = fetch_latest_release,
    hash_download: Callable[[str], tuple[str, int]] = download_and_sha256,
) -> UpdateResult:
    raw_text = path.read_text(encoding="utf-8")
    spec = parse_cask(raw_text, path)
    current_tuple = parse_stable_version(spec.version)

    release = fetch_release(spec.owner, spec.repo, token)
    if release.get("draft") or release.get("prerelease"):
        raise RuntimeError(
            f"{spec.owner}/{spec.repo} latest release is draft or prerelease: {release.get('tag_name')!r}"
        )

    tag_name = release.get("tag_name")
    if not isinstance(tag_name, str) or not tag_name:
        raise RuntimeError(f"{spec.owner}/{spec.repo} latest release has no tag_name")

    latest_version = extract_version_from_tag(tag_name, spec.tag_template)
    latest_tuple = parse_stable_version(latest_version)

    if latest_tuple == current_tuple:
        return UpdateResult(
            token=spec.token,
            path=path.as_posix(),
            status="up-to-date",
            old_version=spec.version,
            new_version=latest_version,
        )

    if latest_tuple < current_tuple:
        return UpdateResult(
            token=spec.token,
            path=path.as_posix(),
            status="skipped",
            old_version=spec.version,
            new_version=latest_version,
            error=f"current version {spec.version} is newer than GitHub latest {latest_version}",
        )

    release_assets = {
        asset["name"]: asset
        for asset in release.get("assets", [])
        if isinstance(asset, dict) and isinstance(asset.get("name"), str)
    }

    expected = expected_assets(spec, latest_version)
    new_shas: dict[str, str] = {}
    for key, (asset_name, download_url) in expected.items():
        asset = release_assets.get(asset_name)
        if asset is None:
            raise RuntimeError(
                f"release {tag_name} of {spec.owner}/{spec.repo} is missing asset {asset_name!r}"
            )
        if asset.get("size", 0) <= 0:
            raise RuntimeError(f"release asset {asset_name!r} has invalid size {asset.get('size')!r}")

        computed_sha, size = hash_download(download_url)
        api_digest = asset.get("digest")
        if isinstance(api_digest, str) and api_digest.startswith("sha256:"):
            expected_digest = api_digest.removeprefix("sha256:").lower()
            if computed_sha != expected_digest:
                raise RuntimeError(
                    f"sha256 mismatch for {asset_name}: downloaded {computed_sha}, GitHub API digest {expected_digest}"
                )
        if isinstance(asset.get("size"), int) and size != asset["size"]:
            raise RuntimeError(
                f"size mismatch for {asset_name}: downloaded {size} bytes, GitHub API reported {asset['size']} bytes"
            )
        new_shas[key] = computed_sha

    updated_text = render_updated_cask(raw_text, spec, latest_version, new_shas)
    if dry_run:
        return UpdateResult(
            token=spec.token,
            path=path.as_posix(),
            status="dry-run",
            old_version=spec.version,
            new_version=latest_version,
        )

    atomic_write(path, updated_text)
    return UpdateResult(
        token=spec.token,
        path=path.as_posix(),
        status="updated",
        old_version=spec.version,
        new_version=latest_version,
    )


def format_summary(results: list[UpdateResult]) -> str:
    lines = [
        "## Homebrew Tap Cask Update",
        "",
        "| Cask | Status | Version | Detail |",
        "| --- | --- | --- | --- |",
    ]
    for r in results:
        if r.status in ("updated", "dry-run") and r.new_version:
            ver = f"`{r.old_version}` → `{r.new_version}`"
        else:
            ver = f"`{r.old_version}`"
        detail = r.error or ""
        lines.append(f"| `{r.token}` | `{r.status}` | {ver} | {detail} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update Homebrew casks from GitHub Releases.")
    parser.add_argument("--casks-dir", type=pathlib.Path, default=pathlib.Path("Casks"))
    parser.add_argument("--cask", default="", help="Optional single cask token to check.")
    parser.add_argument("--dry-run", action="store_true", help="Do not modify cask files.")
    parser.add_argument("--json-out", type=pathlib.Path, default=None)
    parser.add_argument("--summary-file", type=pathlib.Path, default=None)
    args = parser.parse_args(argv)

    if not args.casks_dir.is_dir():
        print(f"error: casks directory not found: {args.casks_dir}", file=sys.stderr)
        return 2

    cask_filter = args.cask.strip()
    if cask_filter:
        target = args.casks_dir / f"{cask_filter}.rb"
        if not target.is_file():
            print(f"error: cask not found: {target}", file=sys.stderr)
            return 2
        paths = [target]
    else:
        paths = sorted(args.casks_dir.glob("*.rb"))
        if not paths:
            print(f"error: no cask files found in {args.casks_dir}", file=sys.stderr)
            return 2

    gh_token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or None
    results: list[UpdateResult] = []
    has_error = False

    for path in paths:
        fallback_token = path.stem
        try:
            res = update_single_cask(path, token=gh_token, dry_run=args.dry_run)
        except Exception as exc:  # noqa: BLE001 - report per-cask failure and continue checking others
            has_error = True
            res = UpdateResult(
                token=fallback_token,
                path=path.as_posix(),
                status="error",
                old_version="unknown",
                error=str(exc),
            )
            print(f"[error] {fallback_token}: {exc}", file=sys.stderr)
        else:
            if res.status == "up-to-date":
                print(f"[up-to-date] {res.token} {res.old_version}")
            elif res.status == "updated":
                print(f"[updated] {res.token} {res.old_version} -> {res.new_version}")
            elif res.status == "dry-run":
                print(f"[dry-run] {res.token} {res.old_version} -> {res.new_version}")
            else:
                print(f"[{res.status}] {res.token}: {res.error}")
        results.append(res)

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps([r.to_dict() for r in results], indent=2) + "\n",
            encoding="utf-8",
        )

    summary_path = args.summary_file
    if summary_path is None and os.environ.get("GITHUB_STEP_SUMMARY"):
        summary_path = pathlib.Path(os.environ["GITHUB_STEP_SUMMARY"])
    if summary_path is not None:
        with summary_path.open("a", encoding="utf-8") as handle:
            handle.write(format_summary(results))

    return 1 if has_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
