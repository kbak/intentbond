"""Run the native browser acceptance against a disposable upstream Chopin checkout.

Requires installed IntentBond, Bun, upstream dependencies/built web UI, Playwright
Chromium and a disposable migrated PostgreSQL database. Never points at production.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from importlib.resources import files
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chopin", type=Path, required=True)
    parser.add_argument("--database", required=True, help="Disposable PostgreSQL URL")
    parser.add_argument("--out", type=Path, required=True, help="New external output directory")
    parser.add_argument("--chromium", help="Optional existing Chromium executable")
    args = parser.parse_args()
    root = args.out.resolve()
    repository = Path(__file__).resolve().parents[1]
    if root.is_relative_to(repository):
        parser.error("--out must be outside the source repository")
    root.mkdir(parents=True, exist_ok=False)
    (root / "repo/docs").mkdir(parents=True)
    shutil.copyfile(repository / "docs/spec.md", root / "repo/docs/spec.md")
    shutil.copytree(str(files("intentbond") / "skills"), root / "agent/skills")
    (root / "agent/mcp.json").write_text(
        json.dumps(
            {
                "mcpServers": {
                    "intentbond": {
                        "command": sys.executable,
                        "args": [
                            "-m",
                            "intentbond",
                            "discover",
                            "serve",
                            "--repo",
                            str(root / "repo"),
                            "--state",
                            str(root / "sessions"),
                        ],
                        "cwd": str(root / "repo"),
                        "exposure": "codemode",
                    }
                }
            }
        )
    )
    env = {
        **os.environ,
        "IB_ACCEPTANCE_ROOT": str(root),
        "IB_PYTHON": sys.executable,
        "E2E_DATABASE_URL_2": args.database,
    }
    if args.chromium:
        env["IB_CHROMIUM"] = args.chromium
    # Staging uses upstream module resolution and fixtures; restored even on failure.
    with tempfile.TemporaryDirectory() as saved:
        targets = []
        try:
            for filename in ["acceptance-preload.ts", "acceptance.e2e.ts", "acceptance.config.ts"]:
                target = args.chopin / "e2e" / f"intentbond-{filename}"
                backup = Path(saved) / filename
                if target.exists():
                    shutil.copyfile(target, backup)
                targets.append((target, backup))
                shutil.copyfile(repository / "scripts/chopin" / filename, target)
            result = subprocess.run(
                [
                    "bun",
                    "node_modules/@playwright/test/cli.js",
                    "test",
                    "--config",
                    "e2e/intentbond-acceptance.config.ts",
                ],
                cwd=args.chopin,
                env=env,
                check=False,
            )
            return result.returncode
        finally:
            for target, backup in targets:
                if backup.exists():
                    shutil.copyfile(backup, target)
                else:
                    target.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
