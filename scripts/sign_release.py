"""Create the signed update_manifest.json for a release.

Usage:
    python scripts/sign_release.py --exe ..\\Focus-App\\release\\Intenzone_v1.0.1.exe --version 1.0.1

The private key defaults to ~/.intenzone/update_private_key.pem. The script
computes the executable's SHA-256, signs the canonical manifest payload with
Ed25519, and writes update_manifest.json next to this repository root.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RELEASE_REPO = "ancloas/IntenZone-Release"
DEFAULT_KEY_PATH = Path.home() / ".intenzone" / "update_private_key.pem"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_manifest_bytes(
    latest_version: str, download_url: str, sha256: str, release_notes: str = ""
) -> bytes:
    payload = {
        "download_url": download_url,
        "latest_version": latest_version,
        "release_notes": release_notes,
        "sha256": sha256,
    }
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument(
        "--download-url",
        default="",
        help="Defaults to GitHub Releases URL for the canonical release repo.",
    )
    parser.add_argument(
        "--repo",
        default=DEFAULT_RELEASE_REPO,
        help="GitHub owner/repo used when --download-url is omitted.",
    )
    parser.add_argument(
        "--key",
        type=Path,
        default=DEFAULT_KEY_PATH,
        help="Ed25519 private key PEM file.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "update_manifest.json",
    )
    parser.add_argument(
        "--release-notes",
        default="",
        help="Inline release notes text (signed and shown before updating).",
    )
    parser.add_argument(
        "--notes-file",
        type=Path,
        default=None,
        help="Read release notes from a UTF-8 text/markdown file.",
    )
    args = parser.parse_args()

    exe_path = args.exe.expanduser().resolve()
    if not exe_path.is_file():
        print(f"Executable not found: {exe_path}")
        return 1
    version = str(args.version).strip()
    if not version:
        print("Version is required.")
        return 1
    if args.download_url:
        download_url = args.download_url.strip()
    else:
        download_url = (
            f"https://github.com/{args.repo}/releases/download/"
            f"v{version}/Intenzone_v{version}.exe"
        )
    if not download_url.startswith("https://"):
        print("Download URL must use HTTPS.")
        return 1

    key_path = args.key.expanduser().resolve()
    if not key_path.is_file():
        print(f"Private key not found: {key_path}")
        print("Run scripts/generate_update_key.py first.")
        return 1
    private_key = serialization.load_pem_private_key(
        key_path.read_bytes(), password=None
    )
    if not isinstance(private_key, Ed25519PrivateKey):
        print("Private key is not an Ed25519 key.")
        return 1

    if args.release_notes and args.notes_file:
        print("Use either --release-notes or --notes-file, not both.")
        return 1
    release_notes = args.release_notes or ""
    if args.notes_file is not None:
        notes_path = args.notes_file.expanduser().resolve()
        if not notes_path.is_file():
            print(f"Release notes file not found: {notes_path}")
            return 1
        release_notes = notes_path.read_text(encoding="utf-8").strip()
    release_notes = release_notes.strip()

    digest = sha256_file(exe_path)
    signature = private_key.sign(
        canonical_manifest_bytes(version, download_url, digest, release_notes)
    )
    manifest = {
        "latest_version": version,
        "download_url": download_url,
        "sha256": digest,
        "release_notes": release_notes,
        "signature": base64.b64encode(signature).decode("ascii"),
    }
    out_path = args.out.expanduser().resolve()
    out_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"Version: {version}")
    print(f"Download URL: {download_url}")
    print(f"SHA-256: {digest}")
    print(f"Release notes: {len(release_notes)} character(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
