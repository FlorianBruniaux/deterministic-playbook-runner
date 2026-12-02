"""Check tracked Markdown targets and accidental workstation paths, offline."""
import argparse
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    tracked = subprocess.check_output(
        ['git', '-C', str(root), 'ls-files', '-z', '--', '*.md', 'llms.txt']).decode().split('\0')
    errors, references = [], 0
    for name in filter(None, tracked):
        source = root / name
        if not source.is_file():
            errors.append(f'{name}: tracked document is missing')
            continue
        text = source.read_text()
        if re.search(r'(?<![A-Za-z0-9:/])/(?:Users|home|private/tmp)/|file://|[A-Za-z]:\\Users\\', text):
            errors.append(f'{name}: workstation path or local file URL')
        for link in re.findall(r'\]\(([^)]+)\)', text):
            link = link.strip('<>')
            if link.startswith('#') or re.match(r'^(https?://|mailto:)', link):
                continue
            target = (source.parent / unquote(link.split('#')[0])).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f'{name}: missing or escaped local target {link}')
            references += 1
    for error in errors:
        print(error)
    if errors:
        return 1
    print(f'PASS: {references} local references, no detected workstation paths')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
