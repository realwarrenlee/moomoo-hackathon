"""Package tracked/public working-tree files; never include local runtime state."""

import hashlib
import json
import subprocess
import zipfile
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = {
    "README.md", "AGENTS.md", "LICENSE", "THIRD_PARTY_NOTICES.md",
    "pyproject.toml", "requirements.lock", ".env.example", ".gitignore",
}
PUBLIC_DIRS = {"backend", "frontend", "docs", "evidence", "qoder", "scripts", "submission", ".github"}
PRIVATE_PARTS = {"node_modules", ".next", "__pycache__", "private", "data"}


def main():
    listing = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
    ).decode("utf-8")
    files = []
    for name in sorted(set(listing.split("\0")) - {""}):
        parts = PurePosixPath(name).parts
        if name not in ROOT_FILES and parts[0] not in PUBLIC_DIRS:
            continue
        if PRIVATE_PARTS.intersection(parts) or name.endswith((".local.json", ".db", ".sqlite3", ".pyc")):
            continue
        if PurePosixPath(name).name.startswith(".env") and name != ".env.example":
            continue
        if name == "submission/manifest.json":
            continue
        if (ROOT / name).is_file():
            files.append(name)
    manifest = {
        "built_at_utc": datetime.now(UTC).isoformat(),
        "source": "Public working-tree files, including pre-existing uncommitted changes; no commit or upload implied.",
        "files": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files},
    }
    manifest_path = ROOT / "submission/manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    output = ROOT / "data/mootrade-submission.zip"
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in [*files, "submission/manifest.json"]:
            archive.write(ROOT / name, name)
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        assert ".env" not in archive.namelist()
    print(f"Packaged {len(files)} public files plus SHA-256 manifest: {output}")


if __name__ == "__main__":
    main()
