"""ARIA IPTV endpoint checks for authorized streams; no media is downloaded.

This keeps the existing Markdown status vocabulary (stable, unstable,
not-working). An inconclusive check preserves the previous status.
A successful HTTP response is not proof of playable video.
"""
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlsplit

INPUT_DIR = Path("./channels")
TIMEOUT = 8
MAX_WORKERS = 8
TLS_CONTEXT = ssl.create_default_context()

REACHABLE = "reachable"
UNAVAILABLE = "unavailable"
UNVERIFIED = "unverified"

def check_url(url):
    """Check HTTP response headers only, keeping certificate checks enabled."""
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return UNVERIFIED
        if parsed.username is not None or parsed.password is not None:
            return UNVERIFIED
        request = urllib.request.Request(
            url, method="HEAD", headers={"User-Agent": "ARIA Stream Health Check/1.0"}
        )
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=TLS_CONTEXT) as response:
            status = response.getcode()
            content_type = response.headers.get("Content-Type", "").split(";")[0].lower().strip()
            if status is not None and 200 <= status < 300:
                if content_type.startswith(("video/", "audio/")) or content_type in {
                    "application/vnd.apple.mpegurl", "application/x-mpegurl",
                    "application/mpegurl", "application/dash+xml"
                }:
                    return REACHABLE
            return UNVERIFIED
    except urllib.error.HTTPError as error:
        # A definitive not-found or gone response is the only automatic downgrade.
        # Auth errors, unsupported HEAD, throttling and server outages are inconclusive.
        result = UNAVAILABLE if error.code in (404, 410) else UNVERIFIED
        error.close()
        return result
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return UNVERIFIED

def next_status(current, result):
    """Preserve editorial status on inconclusive health checks."""
    if current not in {"stable", "unstable", "not-working"}:
        return current
    if result == UNAVAILABLE:
        return "not-working"
    if result == REACHABLE and current == "not-working":
        return "unstable"  # Never promote an endpoint to stable automatically.
    return current

def process_file(file_path):
    path = Path(file_path)
    with path.open("r", encoding="utf-8", newline="") as source:
        lines = source.readlines()

    entries = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|") or stripped.startswith(("| # |", "|:-")):
            continue
        parts = line.split("|")
        if len(parts) < 7:
            continue
        match = re.search(r"\((.*?)\)", parts[3])
        current = parts[6].strip()
        if match and current in {"stable", "unstable", "not-working"}:
            entries.append((index, match.group(1), current, parts))

    if not entries:
        return False, Counter()

    # Identical endpoints within a file share a single check.
    results = {}
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        pending = {executor.submit(check_url, url): url for url in dict.fromkeys(e[1] for e in entries)}
        for future in as_completed(pending):
            results[pending[future]] = future.result()

    modified = False
    summary = Counter()
    for index, url, current, parts in entries:
        result = results[url]
        summary[result] += 1
        updated = next_status(current, result)
        if updated != current:
            parts[6] = f" {updated} "
            lines[index] = "|".join(parts)
            modified = True

    if modified:
        with path.open("w", encoding="utf-8", newline="") as target:
            target.writelines(lines)
        print(f"Updated {path.name}")
    return modified, summary

def main():
    print("Starting ARIA IPTV endpoint checks. Playback is not tested.")
    files = sorted(INPUT_DIR.glob("*.md"))
    if not files:
        raise SystemExit("No channel Markdown files found; refusing to run generation.")

    modified = False
    totals = Counter()
    for file_path in files:
        changed, summary = process_file(file_path)
        modified |= changed
        totals.update(summary)

    print(f"Reachable media endpoints: {totals[REACHABLE]}")
    print(f"Unavailable responses: {totals[UNAVAILABLE]}")
    print(f"Unverified (previous status retained): {totals[UNVERIFIED]}")
    if modified:
        print("Changes detected. Regenerating IPTV playlists and Markdown...")
        subprocess.run([sys.executable, "channels.py"], check=True)
        subprocess.run([sys.executable, "updater.py"], check=True)
        print("IPTV regeneration complete.")
    else:
        print("No channel status changes.")

if __name__ == "__main__":
    main()
