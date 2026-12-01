"""Generate exact-text EN/FR SVG diagrams using only the Python standard library."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'docs/assets'
C = json.loads((ASSETS / 'identity.json').read_text())['couleurs']

COPY = {
    'en': {
        'subtitle': 'Approved Markdown, controlled operations, verifiable evidence.',
        'stages': [('01 DEFINE', ['Structured', 'Markdown'], ['Known actions', 'Typed conditions']), ('02 APPROVE', ['Reviewed', 'plan'], ['Source and code', 'versions are bound']), ('03 EXECUTE', ['Protected', 'broker'], ['Record begin receipt', 'Execute and validate', 'Record result receipt']), ('04 VERIFY', ['Verified', 'verdict'], ['Recompute outputs', 'Authenticate receipts'])],
        'worker': 'CONFINED WORKER', 'worker_lines': ['Protocol client or optional LLM', 'Requests step identities only'],
        'proof': 'HOST-OWNED EVIDENCE', 'proof_lines': ['Run and input identity · Source and code versions', 'Output hashes · HMAC chain · Condition decisions'],
        'request': 'Current step only', 'receipts': 'Receipts', 'verify': 'Check',
        'scope': 'v0.1 · Local files on macOS · Structured contracts',
        'limit': 'Free-prose translation needs review. The host remains trusted.',
        'alt': 'Four stages: define structured Markdown, approve a version-bound plan, execute through a protected broker, and verify outputs with authenticated evidence. Workers remain confined.'
    },
    'fr': {
        'subtitle': 'Un contrat approuvé, des opérations contrôlées, des preuves vérifiées.',
        'stages': [('01 DÉFINIR', ['Markdown', 'structuré'], ['Actions connues', 'Conditions typées']), ('02 APPROUVER', ['Contrat', 'relu'], ['Source et code', 'liés à une version']), ('03 EXÉCUTER', ['Broker', 'protégé'], ['Reçu avant effet', 'Exécuter et contrôler', 'Reçu de résultat']), ('04 VÉRIFIER', ['Verdict', 'contrôlé'], ['Recalculer les sorties', 'Authentifier les reçus'])],
        'worker': 'WORKER CONFINÉ', 'worker_lines': ['Client protocole ou LLM optionnel', 'Demande une identité d’étape'],
        'proof': 'PREUVES CONSERVÉES PAR L’HÔTE', 'proof_lines': ['Identité du run et de l’entrée · Versions source et code', 'Hashes des sorties · Chaîne HMAC · Conditions observées'],
        'request': 'Étape courante', 'receipts': 'Reçus', 'verify': 'Contrôle',
        'scope': 'v0.1 · Fichiers locaux sur macOS · Contrats structurés',
        'limit': 'La prose libre demande une relecture. L’hôte reste de confiance.',
        'alt': 'Quatre étapes : définir un Markdown structuré, approuver une version, exécuter via un broker protégé, puis vérifier les sorties et les reçus. Le worker reste confiné.'
    }
}


def rect(x, y, w, h, fill, stroke=None, radius=18):
    border = f' stroke="{stroke}" stroke-width="2"' if stroke else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"{border}/>'


def text(x, y, content, size=22, fill=None, weight=400):
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill or C["ink"]}">{escape(content)}</text>'


def arrow(x1, y1, x2, y2, color):
    if y1 == y2:
        sign = 1 if x2 > x1 else -1
        head = f'{x2},{y2} {x2-10*sign},{y2-6} {x2-10*sign},{y2+6}'
    else:
        sign = 1 if y2 > y1 else -1
        head = f'{x2},{y2} {x2-6},{y2-10*sign} {x2+6},{y2-10*sign}'
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3"/><polygon points="{head}" fill="{color}"/>'


def generate(lang):
    d = COPY[lang]
    body = rect(0, 0, 1600, 1040, C['page'], radius=0)
    body += rect(96, 65, 8, 92, C['marqueur'], radius=4)
    body += text(126, 112, 'Deterministic Playbook Runner', 48, weight=700)
    body += text(126, 158, d['subtitle'], 24, C['ink2'])
    for i, (label, title, lines) in enumerate(d['stages']):
        x = 96 + i * 368
        active = i == 2
        body += rect(x, 245, 304, 325, C['accent'] if active else C['card'], C['accent'] if active else C['border'])
        foreground = C['onAccent'] if active else C['ink']
        detail = C['onAccentSoft'] if active else C['ink2']
        body += text(x + 26, 286, label, 18, foreground if active else C['marqueur'], 700)
        for j, line in enumerate(title):
            body += text(x + 26, 345 + 40 * j, line, 32, foreground, 700)
        for j, line in enumerate(lines):
            body += text(x + 26, 452 + 30 * j, line, 21, detail)
        if i < 3:
            body += arrow(x + 316, 405, x + 354, 405, C['marqueur'])
    # Separate request and proof channels: a worker has no signing/control authority.
    body += rect(96, 675, 480, 160, C['card'], C['border'])
    body += text(124, 715, d['worker'], 20, C['warn'], 700)
    for j, line in enumerate(d['worker_lines']):
        body += text(124, 759 + 31 * j, line, 21, C['ink2'])
    body += '<path d="M336 675 V620 H984" fill="none" stroke="' + C['warn'] + '" stroke-width="3"/>'
    body += arrow(984, 620, 984, 580, C['warn'])
    body += text(430, 608, d['request'], 18, C['warn'])
    body += rect(656, 675, 848, 160, C['card'], C['border'])
    body += text(684, 715, d['proof'], 20, C['marqueur'], 700)
    for j, line in enumerate(d['proof_lines']):
        body += text(684, 759 + 31 * j, line, 21, C['ink2'])
    body += arrow(1080, 580, 1080, 665, C['marqueur'])
    body += text(1100, 625, d['receipts'], 18, C['ink2'])
    body += arrow(1360, 665, 1360, 580, C['marqueur'])
    body += text(1380, 625, d['verify'], 18, C['ink2'])
    body += text(96, 913, d['scope'], 24, weight=700)
    body += text(96, 955, d['limit'], 22, C['ink2'])
    body += text(96, 1000, 'github.com/FlorianBruniaux/deterministic-playbook-runner', 18, C['ink3'])
    svg = '<?xml version="1.0" encoding="UTF-8"?>\n' + f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1040" viewBox="0 0 1600 1040" role="img"><title>Deterministic Playbook Runner</title><desc>{escape(d["alt"])}</desc>{body}</svg>\n'
    target = ASSETS / ('dpr-workflow' + ('.fr' if lang == 'fr' else '') + '.svg')
    target.write_text(svg)
    return target


if __name__ == '__main__':
    for language in COPY:
        print(generate(language))
