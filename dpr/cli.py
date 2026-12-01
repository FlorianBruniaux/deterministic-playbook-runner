"""Local host CLI. Approval is an explicit action by the trusted operator."""
import argparse
import json
import re
import sys
from pathlib import Path
from .approval import approve, host_key, load_approval
from .compiler import compile_markdown, plan_hash
from .io import read
from .runner import run_approved
from .verifier import verify


def draft(text):
    sections = re.split(r'^## (.+)$', text, flags=re.MULTILINE)
    if len(sections) < 3:
        sections = ['', 'Unresolved playbook', text]
    ids = [f'S{i:02}' for i in range(1, len(sections) // 2 + 1)]
    declaration = {'schema': 1, 'id': 'import-candidate', 'steps': ids}
    result = '# Import candidate\n\nUNRESOLVED: translate and review every obligation before approval.\n\n```dpr-playbook\n' + json.dumps(declaration, indent=2) + '\n```\n\n'
    if sections[0].strip():
        result += 'Original preamble:\n\n' + '\n'.join('> ' + line for line in sections[0].splitlines()) + '\n\n'
    for i, identifier in enumerate(ids):
        title, body = sections[2 * i + 1], sections[2 * i + 2]
        # Render the original text as quoted prose, not executable fenced content.
        original = '\n'.join('> ' + line for line in (title + '\n' + body).splitlines())
        step = {'id': identifier, 'action': 'UNRESOLVED', 'args': {}}
        result += f'## {identifier} Imported obligation\n\n{original}\n\n```dpr-step\n{json.dumps(step, indent=2)}\n```\n\n'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description='Run approved structured Markdown with protected host evidence')
    parser.add_argument('--trust', type=Path, default=Path('.dpr'))
    commands = parser.add_subparsers(dest='command', required=True)
    compile_parser = commands.add_parser('compile')
    compile_parser.add_argument('source', type=Path)
    approve_parser = commands.add_parser('approve')
    approve_parser.add_argument('source', type=Path)
    approve_parser.add_argument('--expect', required=True, help='Reviewed plan SHA-256 from compile')
    run_parser = commands.add_parser('run')
    run_parser.add_argument('approval')
    run_parser.add_argument('input', type=Path)
    run_parser.add_argument('--run-dir', type=Path, required=True)
    run_parser.add_argument('--worker', choices=['protocol', 'codex'], default='protocol')
    run_parser.add_argument('--resume', action='store_true')
    run_parser.add_argument('--start-at')
    verify_parser = commands.add_parser('verify')
    verify_parser.add_argument('approval')
    verify_parser.add_argument('run', type=Path)
    verify_parser.add_argument('--run-id', required=True)
    verify_parser.add_argument('--input', type=Path, required=True)
    draft_parser = commands.add_parser('draft')
    draft_parser.add_argument('source', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'compile':
            plan = compile_markdown(read(args.source).decode())
            result = {'plan_sha256': plan_hash(plan), 'plan': plan}
        elif args.command == 'approve':
            result = {'approval': approve(args.source, args.trust, args.expect)}
        elif args.command == 'run':
            result = run_approved(args.trust, args.approval, args.input, args.run_dir, args.worker, args.resume, args.start_at)
        elif args.command == 'verify':
            approval = load_approval(args.trust, args.approval)
            result = verify(args.run, args.run_id, args.input, approval, host_key(args.trust))
        else:
            print(draft(read(args.source).decode()), end='')
            return 0
        print(json.dumps(result, ensure_ascii=False, indent=2))
        verdict = result.get('verdict')
        if isinstance(verdict, dict):
            verdict = verdict['verdict']
        return 0 if verdict in {None, 'COMPLET'} else 2
    except (ValueError, OSError, KeyError, TypeError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 2
