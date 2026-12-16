#!/usr/bin/env python3
"""Count a spoken body or a post preview; optionally check five metadata tags."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path, help='UTF-8 file containing only script or preview text')
    parser.add_argument('--kind', choices=['script', 'preview'], required=True)
    parser.add_argument('--minutes', type=float, default=3)
    parser.add_argument('--tags', nargs='*', help='Optional five nonempty distinct post tags')
    args = parser.parse_args()
    if args.minutes <= 0:
        parser.error('--minutes must be positive')
    body = args.path.read_text(encoding='utf-8').strip()
    if args.kind == 'script':
        count = sum(not ch.isspace() for ch in body)
        low, high = round(750 * args.minutes / 3), round(950 * args.minutes / 3)
    else:
        count, low, high = len(body), 120, 150
    tags_ok = args.tags is None or (len(args.tags) == 5 and all(t.strip() for t in args.tags)
                                  and len({t.strip().casefold() for t in args.tags}) == 5)
    passed = low <= count <= high and tags_ok
    print(json.dumps({'kind': args.kind, 'characters': count, 'range': [low, high],
                      'length_ok': low <= count <= high, 'tags_ok': tags_ok, 'passed': passed},
                     ensure_ascii=False))
    raise SystemExit(0 if passed else 1)


if __name__ == '__main__':
    main()
