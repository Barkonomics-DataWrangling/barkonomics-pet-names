"""Reject visible R implementation code outside synchronized R tabs."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
files = json.loads((root / 'translations/report_steps.json').read_text())
failures = []
shared = 0
for filename in files:
    stack = []
    tab = None
    block = None
    for number, line in enumerate((root / filename).read_text().splitlines(), 1):
        if line.startswith('```'):
            if block is None:
                block = {'r': line == '```{r}', 'lines': [], 'line': number,
                         'r_tab': any(stack) and tab == 'R'}
            else:
                if block['r'] and not block['r_tab']:
                    options = '\n'.join(block['lines'])
                    hidden = re.search(r'^#\| (echo|include): false\s*$', options, re.M)
                    if not hidden:
                        failures.append(f"{filename}:{block['line']}")
                    shared += 1
                block = None
            continue
        if block is not None:
            block['lines'].append(line)
            continue
        if re.match(r'^:::+\s*\{', line):
            stack.append('panel-tabset' in line and 'framework' in line)
        elif re.match(r'^:::+\s*$', line):
            if stack:
                stack.pop()
            if not any(stack):
                tab = None
        elif any(stack) and line.startswith('###### '):
            tab = line[7:].strip()
if failures:
    raise SystemExit('Visible R outside R tabs: ' + ', '.join(failures))
print(f'PASS: {shared} shared/helper R chunks hide their code; workflow R implementations remain in R tabs.')
print('The separate, explicitly labeled course setup chunks are retained as supplied by the course template.')

# Optional rendered-output audit checks actual panel ancestry, including hand-authored tabs.
if __name__ == '__main__':
    import sys
    from html.parser import HTMLParser

    if len(sys.argv) > 1:
        class DisplayAudit(HTMLParser):
            def __init__(self):
                super().__init__()
                self.stack = []
                self.visible_r = []
                self.labels = {}

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag == 'code' and 'r' in attrs.get('class', '').split():
                    ids = [a.get('id', '') for _, a in self.stack]
                    panels = [a for _, a in self.stack if 'tab-pane' in a.get('class', '').split()]
                    self.visible_r.append((ids, panels[-1].get('aria-labelledby') if panels else None))
                if tag not in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
                    self.stack.append((tag, attrs))

            def handle_endtag(self, tag):
                for i in range(len(self.stack) - 1, -1, -1):
                    if self.stack[i][0] == tag:
                        del self.stack[i:]
                        break

            def handle_data(self, data):
                for _, attrs in self.stack:
                    if attrs.get('role') == 'tab':
                        key = attrs.get('id')
                        self.labels[key] = self.labels.get(key, '') + data

        audit = DisplayAudit()
        audit.feed(Path(sys.argv[1]).read_text())
        stray = [(ids, panel) for ids, panel in audit.visible_r
                 if audit.labels.get(panel, '').strip() != 'R'
                 and not any(value == 'course-setup' or value.startswith('course-setup-') for value in ids)]
        if stray:
            raise SystemExit(f'Rendered R code outside R tabs: {stray}')
        print(f'PASS: all {len(audit.visible_r)} rendered R code blocks belong to R tabs or explicitly labeled course setup.')
