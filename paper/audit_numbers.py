"""Check every number in the paper against NUMBERS.md.

The paper argues that a figure without provenance should not be published.
This applies that rule to the paper itself: every numeric literal in
sections/*.tex must appear in NUMBERS.md or CLAIM_AUDIT.md, or it is not
traceable and must be cut.

Run it again after the human rewrite - a rewrite is exactly when an untraced
number gets introduced.

Usage
-----
    python -m paper.audit_numbers
"""

import pathlib, re

BS = chr(92)
paper = pathlib.Path('paper')
numbers_md = (paper / 'NUMBERS.md').read_text(encoding='utf-8')
claim_md = (paper / 'CLAIM_AUDIT.md').read_text(encoding='utf-8')
reference = numbers_md + claim_md

# Structural / typographic numbers that are not claims.
EXEMPT = {
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12',
    '100', '2020', '2021', '2023', '2024', '2025', '2026', '2017', '2014',
    '0.5', '1.0', '1.06',
}

NUM = re.compile(r'(?<![\w.])(-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+\.\d+|-?\d+)(?![\w])')

missing, checked = {}, 0
for f in sorted((paper / 'sections').glob('*.tex')):
    text = f.read_text(encoding='utf-8')
    text = re.sub(r'%.*', '', text)
    # strip latex commands that carry sizing/spacing numbers
    text = re.sub(r'\\includegraphics(\[[^\]]*\])?\{[^}]*\}', ' ', text)
    text = re.sub(r'\\label\{[^}]*\}|\\ref\{[^}]*\}|\\cite\{[^}]*\}', ' ', text)
    for m in NUM.finditer(text):
        lit = m.group(1)
        if lit in EXEMPT:
            continue
        checked += 1
        bare = lit.replace(',', '')
        # accept if the literal, or its comma-free form, appears in the trace docs
        alt = bare.lstrip('-')
        if (lit in reference or bare in reference
                or bare.replace('-', chr(8722)) in reference
                or (lit.startswith('-') and alt in reference)):
            continue
        ctx = ' '.join(text[max(0, m.start() - 55):m.start() + 45].split())
        missing.setdefault(f.name, []).append((lit, ctx))

print(f"numbers checked in sections/*.tex: {checked}")
if not missing:
    print("ALL traced to NUMBERS.md / CLAIM_AUDIT.md")
else:
    print(f"UNTRACED in {len(missing)} file(s):")
    for fname, items in missing.items():
        for lit, ctx in items:
            print(f"  {fname:<28s} {lit:<12s} ...{ctx[:78]}")
