#!/usr/bin/env python3
"""Run task templates through the repository CLI; optionally fetch demo audio."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import urllib.request

EXAMPLES = Path(__file__).resolve().parent
CATALOG = EXAMPLES / 'tasks/catalog.json'


def download_audio(entries):
    """Fetch fixed public demo files, verify SHA256, and never replace a file."""
    destination = EXAMPLES / 'demo-audios'
    destination.mkdir(exist_ok=True)
    for name, entry in entries.items():
        target = destination / name
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest() != entry['sha256']:
                raise ValueError(f'{target}: existing file differs; move it aside before downloading')
            print(f'Verified existing audio: {name}')
            continue
        temporary = None
        try:
            digest = hashlib.sha256()
            size = 0
            with tempfile.NamedTemporaryFile(dir=destination, prefix='.download-', delete=False) as out:
                temporary = Path(out.name)
                with urllib.request.urlopen(entry['url'], timeout=30) as response:
                    while block := response.read(64 * 1024):
                        size += len(block)
                        if size > entry['bytes']:
                            raise ValueError(f'{name}: download exceeds expected size')
                        digest.update(block)
                        out.write(block)
            if size != entry['bytes'] or digest.hexdigest() != entry['sha256']:
                raise ValueError(f'{name}: audio checksum or size mismatch')
            # An exclusive link prevents replacing a concurrent download or user file.
            os.link(temporary, target)
            print(f'Downloaded and verified audio: {name}')
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def main(argv=None):
    catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true', help='List task IDs and default audio availability')
    parser.add_argument('--download-demo-audio', action='store_true', help='Download six fixed official demo clips')
    parser.add_argument('--task', choices=list(catalog['tasks']), help='Task template ID from --list')
    parser.add_argument('--audio', nargs='+', help='Override with 1–2 local audio paths, relative to the current directory')
    parser.add_argument('--question', help='Override the natural-language question')
    parser.add_argument('--criteria', help='Override candidates or ordered levels as JSON')
    parser.add_argument('--score-values', help='Override the Score mapping as a JSON array')
    parser.add_argument('--checkpoint', type=Path, help='HF Jev directory; otherwise use JEV_CHECKPOINT')
    parser.add_argument('--variant', choices=['qwen-audio-3.1-jev', 'qwen-audio-3.1-jev-tiny', 'base', 'tiny'])
    parser.add_argument('--seq-length', type=int, choices=[2048, 4096, 8192])
    parser.add_argument('--output', type=Path, help='New result file; existing files are never overwritten')
    parser.add_argument('--validate-only', action='store_true', help='Validate request and local paths without weights/GPU')
    args = parser.parse_args(argv)
    try:
        if args.list:
            for name, entry in catalog['tasks'].items():
                request = entry['request']
                paths = request.get('audio', [])
                audio = ('download demo audio' if any(p.startswith('demo-audios/') for p in paths)
                         else 'bundled audio' if paths else 'supply --audio')
                mode = 'streaming' if request.get('streaming') else 'complete audio'
                print(f"{name:24} {request['task']:6} {mode:14} {audio:20} {entry['title']}")
        if args.download_demo_audio:
            download_audio(catalog['audio_downloads'])
        if not args.task:
            if args.list or args.download_demo_audio:
                return 0
            parser.error('choose --task, --list, or --download-demo-audio')

        request = dict(catalog['tasks'][args.task]['request'])
        if args.audio:
            request['audio'] = [str(Path(p).expanduser().resolve()) for p in args.audio]
        else:
            if not request.get('audio'):
                raise ValueError('this template needs your audio: add --audio /path/to/recording.wav')
            request['audio'] = [str(EXAMPLES / p) for p in request['audio']]
        if args.question is not None:
            request['question'] = args.question
        for field in ('criteria', 'score_values'):
            if getattr(args, field) is not None:
                request[field] = json.loads(getattr(args, field))
        if any(not Path(p).is_file() for p in request['audio']):
            raise ValueError('audio missing; run --download-demo-audio for site clips, or provide --audio')

        # Reuse the CLI's protocol, checkpoint, output-path, and inference checks.
        from qwen_audio_jev.cli import main as cli_main

        with tempfile.TemporaryDirectory(prefix='jev-task-demo-') as temporary:
            path = Path(temporary) / 'request.json'
            path.write_text(json.dumps(request, ensure_ascii=False), encoding='utf-8')
            command = ['--input', str(path)]
            for field in ('checkpoint', 'variant', 'seq_length', 'output'):
                value = getattr(args, field)
                if value is not None:
                    command.extend(['--' + field.replace('_', '-'), str(value)])
            if request.get('streaming') and args.variant is None:
                command.extend(['--variant', 'qwen-audio-3.1-jev-tiny'])
            if args.validate_only:
                command.append('--validate-only')
            return cli_main(command)
    except (OSError, ValueError) as error:
        print(f'{type(error).__name__}: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
