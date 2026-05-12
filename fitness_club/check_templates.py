import os, re
from pathlib import Path

base = Path('/app')
templates_dir = base / 'templates'
rendered = set()
for root, dirs, files in os.walk(base):
    for f in files:
        if f.endswith('.py') and 'migrations' not in root:
            p = os.path.join(root, f)
            try:
                with open(p) as fh:
                    content = fh.read()
                for m in re.finditer(r"render\(request,\s*['\"]([^'\"]+)['\"]", content):
                    rendered.add(m.group(1))
            except Exception:
                pass

missing = []
for t in sorted(rendered):
    full = templates_dir / t
    if not full.exists():
        missing.append(t)

print(f'Total templates: {len(rendered)}, Missing: {len(missing)}')
for m in missing:
    print('MISSING:', m)
