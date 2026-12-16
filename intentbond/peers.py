"""Read-only Python AST structural-peer inspection cues.

Uses Python's standard-library ``ast`` module over selected UTF-8 Python files
to surface sibling methods, dispatch families, subclass overrides, shared
``self`` field families, shared-helper callers, and majority-vs-minority
implementation asymmetries without executing or modifying target source.
"""

from __future__ import annotations

import ast
import os
import stat
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from .common import CheckError, relative_path

IGNORED_DIRS = frozenset(
    {
        ".git",
        ".hypothesis",
        ".intentbond",
        ".pytest_cache",
        ".ruff_cache",
        ".venv",
        "__pycache__",
        "build",
        "dist",
        "venv",
    }
)

PREFIX_FAMILIES = (
    "_print_",
    "_eval_",
    "bc_",
    "visit_",
    "handle_",
    "do_",
    "parse_",
    "on_",
    "cmd_",
)

DUNDER_SLOT_SKIP = frozenset(
    {
        "__eq__",
        "__ge__",
        "__gt__",
        "__hash__",
        "__init__",
        "__le__",
        "__lt__",
        "__ne__",
        "__new__",
        "__post_init__",
        "__repr__",
        "__str__",
    }
)

TRIVIAL_CALLS = frozenset(
    {
        "add",
        "all",
        "any",
        "append",
        "bool",
        "bytes",
        "clear",
        "copy",
        "decode",
        "dict",
        "discard",
        "encode",
        "endswith",
        "enumerate",
        "extend",
        "float",
        "format",
        "get",
        "getattr",
        "hasattr",
        "id",
        "int",
        "isinstance",
        "issubclass",
        "items",
        "iter",
        "join",
        "keys",
        "len",
        "list",
        "lower",
        "lstrip",
        "max",
        "min",
        "next",
        "object",
        "pop",
        "print",
        "range",
        "remove",
        "replace",
        "repr",
        "reversed",
        "rstrip",
        "set",
        "setattr",
        "setdefault",
        "sorted",
        "split",
        "splitlines",
        "startswith",
        "str",
        "strip",
        "sum",
        "super",
        "tuple",
        "type",
        "update",
        "upper",
        "values",
        "zip",
    }
)

LIMITATIONS = [
    "Python AST structural-peer extraction is a syntactic inspection cue, not sound static analysis, behavioral equivalence, or proof of a defect.",
    "An asymmetry between peers may reflect an intentional exception, an infallible callee, or a different contract; verify reachability, callee behavior, and documented intent before claiming a defect or changing requirements.",
    "Dynamic dispatch, metaclass generation, runtime monkey-patching, and definitions outside the selected files are not resolved.",
    "This command is read-only and advisory; it does not alter ib check, ib verify, OFT traceability, or semantic review gates.",
]


@dataclass
class _PyFunc:
    qualname: str
    class_name: str | None
    method_name: str
    bases: list[str]
    rel_path: str
    start_line: int
    end_line: int
    calls: set[str] = field(default_factory=set)
    self_attrs: set[str] = field(default_factory=set)
    self_calls: set[str] = field(default_factory=set)
    raises: set[str] = field(default_factory=set)

    @property
    def key(self) -> tuple[str, str, int]:
        return (self.rel_path, self.qualname, self.start_line)


def _expr_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _expr_name(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return None


def _prefix_family(name: str) -> str | None:
    for prefix in PREFIX_FAMILIES:
        if name.startswith(prefix) and len(name) > len(prefix):
            return prefix
    return None


def _check_no_symlink_parents(root: Path, rel: str) -> Path:
    path = root / rel
    if any(p.is_symlink() for p in path.parents if p != root and p.is_relative_to(root)):
        raise CheckError(f"Source path has a symlink parent: {rel}")
    return path


# [impl->req~ib-python-peer-inspection~1]
def _collect_python_files(root: Path, inputs: list[str]) -> list[str]:
    selected: set[str] = set()
    for raw in inputs:
        rel = relative_path(raw)
        target = _check_no_symlink_parents(root, rel)
        try:
            info = target.lstat()
        except FileNotFoundError as exc:
            raise CheckError(f"Path not found: {rel}") from exc
        if stat.S_ISLNK(info.st_mode):
            raise CheckError(f"Explicit symlink input is not supported: {rel}")
        if stat.S_ISREG(info.st_mode):
            if not rel.endswith(".py"):
                raise CheckError(f"Expected a Python (.py) file or directory: {rel}")
            selected.add(rel)
            continue
        if not stat.S_ISDIR(info.st_mode):
            raise CheckError(f"Expected a regular Python file or directory: {rel}")
        for dirpath, dirnames, filenames in os.walk(target, topdown=True, followlinks=False):
            current = Path(dirpath)
            dirnames[:] = sorted(
                name
                for name in dirnames
                if name not in IGNORED_DIRS
                and not name.endswith(".egg-info")
                and not (current / name).is_symlink()
            )
            for fname in sorted(filenames):
                if not fname.endswith(".py"):
                    continue
                fpath = current / fname
                if fpath.is_symlink():
                    continue
                try:
                    finfo = fpath.lstat()
                except OSError:
                    continue
                if not stat.S_ISREG(finfo.st_mode):
                    continue
                selected.add(fpath.relative_to(root).as_posix())
    files = sorted(selected)
    if not files:
        raise CheckError("No Python (.py) files found in selection")
    return files


def _parse_python_file(path: Path, rel_path: str) -> tuple[list[_PyFunc], str | None]:
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        return [], f"Cannot read file: {exc}"
    try:
        source = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [], f"Invalid UTF-8: {exc}"
    try:
        tree = ast.parse(source, filename=rel_path)
    except SyntaxError as exc:
        location = f"line {exc.lineno}: " if exc.lineno else ""
        return [], f"SyntaxError: {location}{exc.msg}"

    funcs: list[_PyFunc] = []

    def analyze_func(
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        cls_name: str | None,
        bases: list[str],
    ) -> _PyFunc:
        qual = f"{cls_name}.{node.name}" if cls_name else node.name
        pf = _PyFunc(
            qualname=qual,
            class_name=cls_name,
            method_name=node.name,
            bases=bases,
            rel_path=rel_path,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", None) or node.lineno,
        )
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call):
                cname = _expr_name(sub.func)
                if cname:
                    pf.calls.add(cname)
                    if cname.startswith("self."):
                        pf.self_calls.add(cname.split(".", 1)[1])
            elif isinstance(sub, ast.Attribute):
                if isinstance(sub.value, ast.Name) and sub.value.id == "self":
                    pf.self_attrs.add(sub.attr)
            elif isinstance(sub, ast.Raise) and sub.exc is not None:
                exc_node = sub.exc.func if isinstance(sub.exc, ast.Call) else sub.exc
                rname = _expr_name(exc_node)
                if rname:
                    pf.raises.add(rname)
        funcs.append(pf)
        return pf

    def walk_class(node: ast.ClassDef, outer_name: str | None) -> None:
        cls_name = f"{outer_name}.{node.name}" if outer_name else node.name
        bases = [name for b in node.bases if (name := _expr_name(b))]
        class_attrs: set[str] = set()
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        class_attrs.add(target.id)
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                class_attrs.add(item.target.id)
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                pf = analyze_func(item, cls_name, bases)
                if item.name == "__init__":
                    pf.self_attrs |= class_attrs
            elif isinstance(item, ast.ClassDef):
                walk_class(item, cls_name)

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            analyze_func(node, None, [])
        elif isinstance(node, ast.ClassDef):
            walk_class(node, None)

    return funcs, None


def _display_names(peers: list[_PyFunc]) -> dict[tuple[str, str, int], str]:
    by_qual: dict[str, list[_PyFunc]] = defaultdict(list)
    for peer in peers:
        by_qual[peer.qualname].append(peer)
    labels: dict[tuple[str, str, int], str] = {}
    for qual, items in by_qual.items():
        if len(items) == 1:
            labels[items[0].key] = qual
            continue
        by_path: dict[str, list[_PyFunc]] = defaultdict(list)
        for item in items:
            by_path[item.rel_path].append(item)
        for rel_path, same_path in by_path.items():
            if len(same_path) == 1:
                labels[same_path[0].key] = f"{rel_path}:{qual}"
            else:
                for item in same_path:
                    labels[item.key] = f"{rel_path}:{qual}:{item.start_line}"
    return labels


def _compute_asymmetries(
    peers: list[_PyFunc],
    labels: dict[tuple[str, str, int], str],
    exclude_features: set[str] | None = None,
) -> list[dict]:
    excluded = exclude_features or set()
    feat_users: dict[str, set[str]] = defaultdict(set)
    for peer in peers:
        label = labels[peer.key]
        for call in peer.self_calls:
            feat = f"self.{call}()"
            if feat not in excluded:
                feat_users[feat].add(label)
        for attr in peer.self_attrs - peer.self_calls:
            feat = f"self.{attr}"
            if feat not in excluded:
                feat_users[feat].add(label)
        for call in peer.calls:
            if not call.startswith("self.") and call not in TRIVIAL_CALLS:
                feat = f"{call}()"
                if feat not in excluded:
                    feat_users[feat].add(label)
        for raised in peer.raises:
            feat = f"raise {raised}"
            if feat not in excluded:
                feat_users[feat].add(label)

    all_labels = {labels[peer.key] for peer in peers}
    n_peers = len(all_labels)
    if n_peers < 2:
        return []
    asymmetries: list[dict] = []
    for feat, users in feat_users.items():
        if 1 <= len(users) < n_peers:
            asymmetries.append(
                {
                    "feature": feat,
                    "present_in": sorted(users),
                    "absent_in": sorted(all_labels - users),
                }
            )
    asymmetries.sort(
        key=lambda item: (
            -(len(item["present_in"]) / n_peers),
            len(item["absent_in"]),
            item["feature"],
        )
    )
    return asymmetries[:12]


def _peer_record(peer: _PyFunc, label: str, role: str = "peer") -> dict:
    return {
        "name": label,
        "path": peer.rel_path,
        "start_line": peer.start_line,
        "end_line": peer.end_line,
        "role": role,
    }


def _match_tokens(pf: _PyFunc) -> set[str]:
    tokens = {pf.qualname, pf.method_name, f"{pf.rel_path}:{pf.qualname}"}
    if pf.class_name is not None:
        tokens.add(pf.class_name)
    return tokens


# [impl->req~ib-python-peer-inspection~1]
def analyze_peers(
    repo: Path,
    paths: list[str] | None = None,
    focus: list[str] | None = None,
    max_groups: int = 14,
) -> dict:
    """Analyze Python structural peers under ``repo`` without executing or modifying source."""
    if isinstance(max_groups, bool) or not isinstance(max_groups, int) or max_groups < 1:
        raise CheckError("--max-groups must be a positive integer")
    try:
        root = Path(repo).resolve(strict=True)
    except OSError as exc:
        raise CheckError(f"Root path not found: {repo}") from exc
    if not root.is_dir():
        raise CheckError(f"Root path is not a directory: {root}")

    selected_inputs = list(paths) if paths else ["."]
    raw_focus = list(focus or [])
    focus_symbols: list[str] = []
    for symbol in raw_focus:
        if not isinstance(symbol, str) or not symbol.strip():
            raise CheckError("Focus symbol must be a nonempty string")
        cleaned = symbol.strip()
        if cleaned not in focus_symbols:
            focus_symbols.append(cleaned)

    rel_files = _collect_python_files(root, selected_inputs)
    all_funcs: list[_PyFunc] = []
    parsed_files: list[str] = []
    unparsed_files: list[dict] = []
    for rel in rel_files:
        funcs, error = _parse_python_file(root / rel, rel)
        if error is not None:
            unparsed_files.append({"path": rel, "error": error})
        else:
            parsed_files.append(rel)
            all_funcs.extend(funcs)

    if not parsed_files:
        first = unparsed_files[0]
        raise CheckError(
            f"No selected Python files could be parsed ({len(unparsed_files)} failed; "
            f"{first['path']}: {first['error']})"
        )

    focus_set = set(focus_symbols)
    matched_focus: set[str] = set()
    for pf in all_funcs:
        matched_focus |= _match_tokens(pf) & focus_set
    unmatched_focus = [sym for sym in focus_symbols if sym not in matched_focus]

    def matches_focus(pf: _PyFunc) -> bool:
        return not focus_set or bool(_match_tokens(pf) & focus_set)

    def direct_focus_hit(pf: _PyFunc) -> bool:
        return bool(
            focus_set and {pf.qualname, pf.method_name, f"{pf.rel_path}:{pf.qualname}"} & focus_set
        )

    by_method: dict[str, list[_PyFunc]] = defaultdict(list)
    by_top_name: dict[str, list[_PyFunc]] = defaultdict(list)
    call_counts: dict[str, int] = defaultdict(int)
    for pf in all_funcs:
        for call in pf.calls:
            call_counts[call] += 1
        if pf.class_name is not None:
            by_method[pf.method_name].append(pf)
        else:
            by_top_name[pf.method_name].append(pf)

    groups: list[dict] = []

    def add_group(
        basis: str,
        group_root: str,
        members: list[_PyFunc],
        priority: int,
        total_family_size: int | None = None,
        delegate_keys: set[tuple[str, str, int]] | None = None,
        exclude_features: set[str] | None = None,
    ) -> None:
        labels = _display_names(members)
        delegates = delegate_keys or set()
        groups.append(
            {
                "basis": basis,
                "root": group_root,
                "total_family_size": total_family_size
                if total_family_size is not None
                else len(members),
                "peers": [
                    _peer_record(
                        peer,
                        labels[peer.key],
                        role="delegate" if peer.key in delegates else "peer",
                    )
                    for peer in members
                ],
                "sibling_asymmetry": _compute_asymmetries(
                    members, labels, exclude_features=exclude_features
                ),
                "_priority": priority,
                "_member_keys": {peer.key for peer in members},
            }
        )

    # 1. Dispatch-slot method peers: same method name across classes + 1-hop top-level delegates.
    for mname, peers in sorted(by_method.items()):
        if mname in DUNDER_SLOT_SKIP or len(peers) < 2 or not any(matches_focus(p) for p in peers):
            continue
        selected_peers = peers[:25]
        delegates: list[_PyFunc] = []
        seen_keys = {p.key for p in selected_peers}
        bare_method = mname.lstrip("_")
        for peer in selected_peers:
            for call in sorted(peer.calls):
                candidates = by_top_name.get(call)
                if not candidates:
                    continue
                same_file = [c for c in candidates if c.rel_path == peer.rel_path]
                if same_file:
                    resolved = same_file
                elif len(candidates) == 1:
                    resolved = candidates
                else:
                    continue
                if call.lstrip("_") != bare_method and call_counts[call] > 3:
                    continue
                for candidate in sorted(
                    resolved, key=lambda item: (item.rel_path, item.start_line)
                ):
                    if candidate.key not in seen_keys:
                        seen_keys.add(candidate.key)
                        delegates.append(candidate)
                    if len(delegates) >= 8:
                        break
                if len(delegates) >= 8:
                    break
            if len(delegates) >= 8:
                break
        extended = selected_peers + delegates
        priority = 100 if any(direct_focus_hit(p) for p in peers) else 85
        add_group(
            "dispatch_slot_method_peers",
            f"*.{mname}",
            extended,
            priority=priority,
            total_family_size=len(peers) + len(delegates),
            delegate_keys={d.key for d in delegates},
        )

    # 2. Prefix-dispatched handler family peers within the same class or module.
    by_family: dict[tuple[str, str], list[_PyFunc]] = defaultdict(list)
    for pf in all_funcs:
        prefix = _prefix_family(pf.method_name)
        if prefix:
            scope_key = f"{pf.rel_path}:{pf.class_name or '<module>'}"
            by_family[(scope_key, prefix)].append(pf)

    for (scope_key, prefix), peers in sorted(by_family.items()):
        if len(peers) < 2 or not any(matches_focus(p) for p in peers):
            continue
        if focus_set:
            focus_peers = [p for p in peers if matches_focus(p)]
            other_peers = [p for p in peers if not matches_focus(p)]
            selected_peers = focus_peers + other_peers[: max(12, 18 - len(focus_peers))]
        else:
            selected_peers = peers[:18]
        add_group(
            "dispatch_family_peers",
            f"{scope_key} :: {prefix}*",
            selected_peers,
            priority=95,
            total_family_size=len(peers),
        )

    # 3. Sibling subclasses sharing a base class and method name.
    by_base_method: dict[tuple[str, str], list[_PyFunc]] = defaultdict(list)
    for pf in all_funcs:
        if pf.class_name is not None:
            for base in pf.bases:
                by_base_method[(base, pf.method_name)].append(pf)

    for (base, mname), peers in sorted(by_base_method.items()):
        if len(peers) < 2 or not any(matches_focus(p) for p in peers):
            continue
        add_group(
            "sibling_subclass_peers",
            f"subclasses({base}).{mname}",
            peers[:20],
            priority=92,
            total_family_size=len(peers),
        )

    # 4. Shared self.<attr> field families and shared helper callers.
    seed_funcs = [p for p in all_funcs if matches_focus(p)]
    shared_attrs: set[str] = set()
    shared_calls: set[str] = set()
    for func in seed_funcs:
        shared_attrs |= func.self_attrs
        shared_calls |= func.self_calls
        shared_calls |= {c for c in func.calls if not c.startswith("self.")}

    for attr in sorted(shared_attrs):
        users = [p for p in all_funcs if attr in p.self_attrs]
        if 2 <= len(users) <= 20:
            add_group(
                "field_family",
                f"self.{attr}",
                users,
                priority=70,
                exclude_features={f"self.{attr}", f"self.{attr}()"},
            )

    for call in sorted(shared_calls):
        if call in TRIVIAL_CALLS:
            continue
        users = [p for p in all_funcs if call in p.calls or call in p.self_calls]
        if 2 <= len(users) <= 20:
            add_group(
                "callers_of",
                call,
                users,
                priority=72,
                exclude_features={f"{call}()", f"self.{call}()"},
            )

    groups.sort(
        key=lambda item: (
            -item["_priority"],
            -(1 if item["sibling_asymmetry"] else 0),
            -len(item["_member_keys"]),
            item["basis"],
            item["root"],
        )
    )

    kept: list[dict] = []
    kept_keys: list[set[tuple[str, str, int]]] = []
    for group in groups:
        gset = group["_member_keys"]
        duplicate = False
        for kset in kept_keys:
            union = gset | kset
            jaccard = len(gset & kset) / len(union) if union else 1.0
            if (gset <= kset or kset <= gset) and jaccard >= 0.9:
                duplicate = True
                break
        if not duplicate:
            kept_keys.append(gset)
            kept.append({k: v for k, v in group.items() if not k.startswith("_")})
        if len(kept) >= max_groups:
            break

    return {
        "schema_version": 1,
        "root": str(root),
        "inputs": selected_inputs,
        "files_analyzed": parsed_files,
        "unparsed_files": unparsed_files,
        "functions_parsed": len(all_funcs),
        "focus_symbols": focus_symbols,
        "unmatched_focus": unmatched_focus,
        "peer_groups": kept,
        "limitations": list(LIMITATIONS),
    }


def _format_peer(peer: dict) -> str:
    suffix = " [delegate]" if peer["role"] == "delegate" else ""
    return f"{peer['name']} ({peer['path']}:{peer['start_line']}-{peer['end_line']}){suffix}"


# [impl->req~ib-python-peer-inspection~1]
def render_peers(report: dict, compact: bool = False) -> str:
    """Render deterministic human-readable text for a Python peer report."""
    lines = [
        f"Python structural peers for: {report['root']}",
        f"Files analyzed: {len(report['files_analyzed'])}",
        f"Functions parsed: {report['functions_parsed']}",
    ]
    if report["focus_symbols"]:
        lines.append("Focus symbols: " + ", ".join(report["focus_symbols"]))
    if report["unmatched_focus"]:
        lines.append("Unmatched focus symbols: " + ", ".join(report["unmatched_focus"]))
    if report["unparsed_files"]:
        lines.append(f"Unparsed files: {len(report['unparsed_files'])}")
        for item in report["unparsed_files"]:
            lines.append(f"  {item['path']}: {item['error']}")
    lines.append(f"Peer groups: {len(report['peer_groups'])}")

    peer_limit = 5 if compact else None
    asym_limit = 3 if compact else 7
    name_limit = 4 if compact else 8

    for index, group in enumerate(report["peer_groups"], 1):
        peers = group["peers"]
        extra = (
            f" (showing {len(peers)} of {group['total_family_size']})"
            if group["total_family_size"] > len(peers)
            else ""
        )
        lines.append("")
        lines.append(f"Group {index}: {group['basis']} — {group['root']}{extra}")
        shown_peers = peers[:peer_limit] if peer_limit is not None else peers
        peer_text = ", ".join(_format_peer(peer) for peer in shown_peers)
        if peer_limit is not None and len(peers) > peer_limit:
            peer_text += f", ... (+{len(peers) - peer_limit} more)"
        lines.append(f"  Peers ({len(peers)}): {peer_text}")
        asymmetries = group["sibling_asymmetry"]
        if asymmetries:
            lines.append("  Sibling asymmetries (present in some peers, absent in others):")
            for asym in asymmetries[:asym_limit]:
                present = ", ".join(asym["present_in"][:name_limit])
                if len(asym["present_in"]) > name_limit:
                    present += f" (+{len(asym['present_in']) - name_limit} more)"
                absent = ", ".join(asym["absent_in"][:name_limit])
                if len(asym["absent_in"]) > name_limit:
                    absent += f" (+{len(asym['absent_in']) - name_limit} more)"
                lines.append(
                    f"    - {asym['feature']}: present in ({present}); absent in ({absent})"
                )
            if len(asymmetries) > asym_limit:
                lines.append(f"    ... ({len(asymmetries) - asym_limit} more asymmetries)")

    lines.append("")
    lines.extend(report["limitations"])
    return "\n".join(lines)
