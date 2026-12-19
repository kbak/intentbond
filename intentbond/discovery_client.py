"""Local agent setup. These operations are never exposed to the MCP server."""

import os
from pathlib import Path

from .common import CheckError, digest, read_json


# [impl->req~ib-discovery-conversation~1]
def install_skill(agent):
    source = Path(__file__).resolve().parent / "skills" / "discover-requirements"
    roots = {"codex": Path.home() / ".agents", "claude": Path.home() / ".claude"}
    targets = [
        root / "skills" / source.name for name, root in roots.items() if agent in ("both", name)
    ]
    if not (source / "SKILL.md").is_file():
        raise CheckError("Packaged discovery skill is missing")
    # Preflight both destinations. Do not take ownership of another skill or broken link.
    for path in targets:
        if path.is_symlink() and path.resolve() == source:
            continue
        if path.exists() or path.is_symlink():
            raise CheckError(
                f"Skill already exists at {path}. Move it first to switch installations."
            )
    for path in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_symlink():
            path.symlink_to(source, target_is_directory=True)
    return targets


def default_state(repo):
    root = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    if not root.is_absolute():
        raise CheckError("XDG_STATE_HOME must be absolute")
    return root / "intentbond/discovery" / digest(os.fsencode(repo.resolve()))[:24]


# [impl->req~ib-discovery-conversation~1]
def list_sessions(repo, directory):
    repo = repo.resolve(strict=True)
    directory = directory.resolve()
    if not repo.is_dir() or directory.is_relative_to(repo):
        raise CheckError("Discovery state must be outside the source repository")
    sessions = []
    for path in sorted(directory.glob("*.json")):
        if path.is_symlink() or not path.is_file():
            continue
        session = read_json(path)
        if (
            isinstance(session, dict)
            and session.get("schema_version") == 1
            and session.get("repo") == str(repo)
            and session.get("id") == path.stem
        ):
            sessions.append({k: session[k] for k in ("id", "goal", "cluster", "revision")})
    return {"sessions": sessions}
