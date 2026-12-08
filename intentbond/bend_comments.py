"""A line-preserving view of Bend 2 hash comments, excluding quoted literals."""

from .common import CheckError


# [impl->req~ib-bend-annotations~1]
def comment_lines(content, path):
    """Return UTF-8 comment text and its original physical line numbers.

    Bend strings can span lines. Backslash escapes protect the next character;
    Unicode escapes have braces. This isolates comments, not program semantics.
    """
    try:
        source = content.decode("utf-8-sig")
    except UnicodeError as exc:
        raise CheckError(f"Cannot read Bend annotations in {path}: {exc}") from exc
    view = ["\n" if c == "\n" else " " for c in source]
    comments = set()
    i, line = 0, 1
    while i < len(source):
        char = source[i]
        if char == "#":
            comments.add(line)
            while i < len(source) and source[i] != "\n":
                view[i] = source[i]
                i += 1
        elif char in {'"', "'"}:
            quote, opening = char, line
            i += 1
            while i < len(source) and source[i] != quote:
                if source[i] == "\\":
                    i += 1
                    if i >= len(source):
                        break
                line += source[i] == "\n"
                i += 1
            if i == len(source):
                raise CheckError(f"{path}:{opening}: unterminated Bend quoted literal")
            i += 1
        else:
            line += char == "\n"
            i += 1
    return "".join(view).encode("utf-8"), comments
