# IntenZone AutoUpdate Server

Small FastAPI service that publishes the signed update manifest to the IntenZone
desktop app. It stores no release binary and no database.

## Endpoint

- `POST /check_update` with `{"current_version": "1.0.1"}`
- Returns `update_available`, `latest_version`, `download_url`, `sha256`,
  `signature`, and signed `release_notes` from `update_manifest.json`.

## One-time key setup

Run on the machine where you sign releases:

```powershell
.\.venv\Scripts\python.exe scripts\generate_update_key.py
```

This writes the private key to `~/.intenzone/update_private_key.pem` (never
commit it) and prints the public key line to embed in Focus-App's
`src/core/update_manifest.py`.

## Publishing a release

1. Build / upload `Intenzone_vX.Y.Z.exe` to the GitHub Releases repo
   (`ancloas/IntenZone-Release`, tag `vX.Y.Z`).
2. Sign the manifest locally:

```powershell
.\.venv\Scripts\python.exe scripts\sign_release.py `
    --exe ..\Focus-App\release\Intenzone_vX.Y.Z.exe `
    --version X.Y.Z `
    --notes-file release_notes\X.Y.Z.md
```

This computes the executable SHA-256, signs the canonical manifest (including
the release notes) with Ed25519, and writes `update_manifest.json`.

3. Commit and push `update_manifest.json`; Render redeploys automatically.
