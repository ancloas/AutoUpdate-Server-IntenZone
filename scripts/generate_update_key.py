"""Generate the Ed25519 keypair used for signed update manifests.

Run this once. The private key is written outside the repository by default;
never commit it or paste it into the server. Copy the printed public key into
Focus-App's src/core/update_manifest.py.
"""

from __future__ import annotations

import argparse
import base64
import stat
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--private-key",
        type=Path,
        default=Path.home() / ".intenzone" / "update_private_key.pem",
        help="Where to store the private key (keep it safe and offline).",
    )
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    path = args.private_key.expanduser().resolve()
    if path.exists() and not args.force:
        print(f"Refusing to overwrite existing key: {path}")
        print("Use --force only if you intentionally want to replace it.")
        return 1

    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pem)
    try:
        path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass

    public_raw = key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    public_b64 = base64.b64encode(public_raw).decode("ascii")
    print(f"Private key written to: {path}")
    print("Keep this file private and backed up; it is not in git.")
    print("Public key for Focus-App src/core/update_manifest.py:")
    print('UPDATE_PUBLIC_KEY_B64 = "%s"' % public_b64)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
