"""Refresh only the marked README statistics block from local M3U metadata.

No stream requests, stream addresses, channel/title lists or secrets are emitted.
"""
from pathlib import Path
import re
from urllib.parse import urlsplit

START = "<!-- ARIA-STATS:START -->"
END = "<!-- ARIA-STATS:END -->"


def valid_url(value):
    try:
        url = urlsplit(value)
        return (
            url.scheme in ("http", "https")
            and bool(url.hostname)
            and url.username is None
            and url.password is None
            and (url.port is None or 0 <= url.port <= 65535)
        )
    except ValueError:
        return False


def read_entries(path, stable):
    """Return unique (group, name) entries and their status, or None if unavailable."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return None
    if not re.match(r"^\s*#EXTM3U(?:\s|$)", text):
        return None
    entries = {}
    pending = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF:"):
            pending = line
            continue
        if not line or line.startswith("#") or pending is None:
            continue
        meta, pending = pending, None
        if not valid_url(line):
            continue
        def attr(name):
            match = re.search(r'(?:^|\s)' + re.escape(name) + r'="([^"]*)"', meta, re.I)
            return match.group(1).strip() if match else ""
        quoted = False
        comma = -1
        for idx, char in enumerate(meta):
            if char == '"':
                quoted = not quoted
            elif char == "," and not quoted:
                comma = idx
                break
        name = (meta[comma + 1:].strip() if comma >= 0 else "") or attr("tvg-name") or (
            "Unnamed title" if stable is None else "Unnamed channel"
        )
        group = attr("group-title") or ("Other titles" if stable is None else "Other regions")
        status = attr("tvg-status") or ("unknown" if stable is None else "stable" if stable else "unstable")
        entries.setdefault((group, name), status)
    return entries


def table(root):
    official = read_entries(root / "aria.m3u", True)
    extended = read_entries(root / "aria+.m3u", False)
    vod = read_entries(root / "playlists/fast.m3u", None)
    merged = None if official is None or extended is None else {**extended, **official}
    def count(entries):
        return "Unavailable" if entries is None else f"{len(entries):,}"
    stable = None if official is None else {key: status for key, status in official.items() if status != "not-working"}
    def groups(entries):
        return "Unavailable" if entries is None else f"{len({key[0] for key in entries}):,}"
    return "\n".join([
        "| Collection | Listed entries | Regions / groups |",
        "|---|---:|---:|",
        f"| IPTV — combined unique listings | {count(merged)} | {groups(merged)} |",
        f"| IPTV — official, not marked offline | {count(stable)} | {groups(stable)} |",
        f"| IPTV — extended playlist | {count(extended)} | {groups(extended)} |",
        f"| VOD — on-demand listings | {count(vod)} | {groups(vod)} |",
    ])


def refresh(root):
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Expected exactly one statistics marker pair in README.md")
    before, rest = original.split(START, 1)
    if END not in rest:
        raise ValueError("Statistics markers are reversed")
    _, after = rest.split(END, 1)
    result = before + START + "\n" + table(root) + "\n" + END + after
    if result == original:
        print("Playlist counts unchanged.")
        return False
    readme.write_text(result, encoding="utf-8")
    print("Updated the marked README statistics block.")
    return True


if __name__ == "__main__":
    refresh(Path(__file__).resolve().parent.parent)
