"""Validate extended M3U channel lists locally without opening any streams."""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

SENSITIVE_KEYS = {
    'access_token', 'token', 'auth', 'authorization', 'password', 'passwd',
    'username', 'user', 'api_key', 'apikey', 'secret', 'signature', 'sig',
    'jwt', 'session', 'sessionid', 'cookie', 'x-amz-signature', 'x-amz-credential'
}
MAX_BYTES = 32 * 1024 * 1024

def url_syntax_error(value):
    """Return a redacted syntax diagnostic, or None. Never open the URL."""
    if not value:
        return "missing URL"
    if chr(92) in value:
        return "URL contains a backslash"
    if any(ord(char) < 32 or ord(char) == 127 or char.isspace() for char in value):
        return "URL contains whitespace or a control character"
    try:
        parsed = urlsplit(value)
        if not parsed.scheme or not parsed.netloc or not parsed.hostname:
            return "missing scheme or host"
        # Accessing .port is essential: urlsplit alone accepts invalid port strings.
        _ = parsed.port
        if parsed.netloc.endswith(":"):
            return "empty port"
    except (ValueError, UnicodeError):
        return "invalid host or port"
    return None


def validate(path, fast=False):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError('playlist exceeds 32 MiB')
    lines = path.read_text(encoding='utf-8-sig').splitlines()
    first = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first is None or not re.match(r'^#EXTM3U(?:\s|$)', lines[first].strip()):
        raise ValueError('missing #EXTM3U header')
    pending = None
    seen = set()
    entries = duplicates = 0
    for number, raw in enumerate(lines[first + 1:], first + 2):
        line = raw.strip()
        if not line:
            continue
        if line.startswith('#EXTINF:'):
            if pending:
                raise ValueError(f'line {pending[0]}: channel has no URL')
            if ',' not in line:
                raise ValueError(f'line {number}: missing channel title separator')
            pending = (number, line)
            continue
        if line.startswith('#'):
            if fast and re.search(r'(?i)(?:authorization|cookie)\s*[:=]', line):
                raise ValueError(f'line {number}: possible private header')
            continue
        if not pending:
            raise ValueError(f'line {number}: URL has no channel metadata')
        if url_syntax_error(line):
            raise ValueError(f'line {number}: {url_syntax_error(line)}')
        try:
            parsed = urlsplit(line)
            if fast:
                if parsed.scheme not in ('http', 'https') or not parsed.hostname:
                    raise ValueError
                if parsed.username is not None or parsed.password is not None:
                    raise ValueError
                if any(key.lower() in SENSITIVE_KEYS for key, _ in parse_qsl(parsed.query, keep_blank_values=True)):
                    raise ValueError
        except ValueError:
            raise ValueError(f'line {number}: invalid or potentially private URL') from None
        key = (pending[1], line)
        if key in seen:
            duplicates += 1
        seen.add(key)
        entries += 1
        pending = None
    if pending:
        raise ValueError(f'line {pending[0]}: channel has no URL')
    if not entries:
        raise ValueError('playlist has no channels')
    if fast and duplicates:
        raise ValueError(f'{duplicates} duplicate channel entries; correct the M3U4U source')
    return entries, duplicates

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fast',action='store_true',help='strict public FAST export validation')
    parser.add_argument('paths',nargs='+')
    args = parser.parse_args()
    failed = False
    for path in args.paths:
        try:
            entries, duplicates = validate(path, args.fast)
            print(f'{Path(path).name}: {entries} entries; {duplicates} exact duplicate entries')
            if duplicates:
                print('Warning: existing IPTV duplicates need a source review.')
        except (OSError, UnicodeError, ValueError) as error:
            # Do not print playlist contents, stream URLs or credentials.
            msg = str(error) if isinstance(error, ValueError) and not isinstance(error, UnicodeError) else 'cannot read playlist'
            print(f'{Path(path).name}: validation failed: {msg}', file=sys.stderr)
            failed = True
    return int(failed)

if __name__ == '__main__':
    sys.exit(main())
