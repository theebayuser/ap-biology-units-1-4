# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Draw figures as they look on a slide, one picture for each step. Usage: uv run --no-project peek.py NAME [NAME ...]
Writes _peek/NAME.png. The dashed frame is the content area of a slide: 1118 x 534 px. Run `lake run versoMain Main.lean` one time first, for the CSS."""
import pathlib, sys
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).parent.resolve(); out = root / '_peek'; out.mkdir(exist_ok=True)
css = ''.join(f'<link rel="stylesheet" href="{(root / "_slides" / c).as_uri()}">' for c in ('lib/katex/katex.min.css', 'theme.css'))
js = '''(k) => { const v = document.querySelector('svg');
  v.querySelectorAll('[data-at]').forEach(e => { const at = e.dataset.at.split(';'), [x, y, r, z] = at[Math.min(k, at.length - 1)].split(',');
    e.style.transition = 'none'; e.style.transform = `translate(${x}px, ${y}px) rotate(${r}deg) scale(${z})`; e.style.opacity = z == 0 ? 0 : 1; });
  v.querySelectorAll('[data-on]').forEach(e => { const [a, b] = e.dataset.on.split('-').map(Number); e.style.transition = 'none'; e.classList.toggle('now', k >= a && k <= b); });
  v.querySelectorAll('.on').forEach(e => e.style.transitionDelay = '0s'); }'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1160, 'height': 580})
    for n in sys.argv[1:]:
        svg = (root / 'figures' / f'{n}.svg').read_text()
        h = out / f'{n}.html'; h.write_text(f'<html><head>{css}<style>body{{margin:0;font-family:"Be Vietnam Pro";color:var(--ink)}} .frame{{position:absolute;left:20px;top:20px;width:1118px;height:534px;outline:2px dashed #f0f;display:flex;flex-direction:column;justify-content:center;align-items:center}} .katex-probe{{position:absolute;left:-99px}}</style></head><body><span class="katex-probe katex">x</span><div class="frame">{svg}</div></body></html>'); pg.goto(h.as_uri())
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        k = svg.count('class="fragment tick"')
        shots = []
        for i in range(k + 1):
            pg.evaluate(js, i); pg.wait_for_timeout(60)
            f = out / f'{n}-{i}.png'; pg.screenshot(path=str(f)); shots.append(f)
        if k == 0: shots[0].rename(out / f'{n}.png')
        print(n, 'steps:', k, '->', ', '.join(str(out / (f'{n}.png' if k == 0 else f'{n}-{i}.png')) for i in range(k + 1)))
    b.close()
