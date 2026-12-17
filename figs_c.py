"""Enzymes and Energy. Blue is water, orange is energy (light, ATP, NADH, FADH2, NADPH, electrons with high energy),
green is the result or the key part. Curves without a source are marked "Example data"."""
from fig import *
import math
W = 1118
import re, fig
def _inner(s):
    s = re.sub(r'_([^_]+)_', r'<tspan dy="6" class="sup">\1</tspan><tspan dy="-6">&#8203;</tspan>', s)
    return re.sub(r'\^([^^]+)\^', r'<tspan dy="-9" class="sup">\1</tspan><tspan dy="9">&#8203;</tspan>', s)
def fix(b):
    """Subscripts inside colored or math text; an upright Delta; a math subscript stays math."""
    b = re.sub(r'(<tspan class="(?:wa|en|m|v)">)([^<]*)</tspan>', lambda m: m[1] + _inner(m[2]) + '</tspan>', b)
    b = b.replace('<tspan class="m">ΔG</tspan>', '<tspan class="mr">Δ</tspan><tspan class="m">G</tspan>')
    return b.replace('<tspan class="m">E</tspan><tspan dy="6" class="sup">', '<tspan class="m">E</tspan><tspan dy="6" class="sup m">')
def save(name, label, w, h, body, steps=0): fig.save(name, label, w, h, fix(body), steps)
OR = 'style="stroke:var(--en)"'
EDGE = 'style="stroke:var(--ink);stroke-width:3;stroke-linejoin:round"'

def darrow(x, y1, y2, c='ln', f='fi', more=''):
    """A vertical arrow with a head at each end."""
    m = (y1 + y2) / 2
    return arrow(x, m, x, y1, c, f, more) + arrow(x, m, x, y2, c, f, more)
def head(x, y, a, f='fi'):
    bx, by = x - 14 * math.cos(a), y - 14 * math.sin(a); u, v = 8 * math.sin(a), -8 * math.cos(a)
    return P(f'M{x:.1f} {y:.1f} L{bx + u:.1f} {by + v:.1f} L{bx - u:.1f} {by - v:.1f} Z', f)
def arc(cx, cy, r, a1, a2, c='ln', f='fi', more=''):
    """An arc from angle a1 to a2 (degrees, clockwise on the screen), with a head at a2."""
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (x1, y1), (x2, y2) = p(a1), p(a2 - 6 * (1 if a2 > a1 else -1))
    big = 1 if abs(a2 - a1) > 180 else 0; sw = 1 if a2 > a1 else 0
    hx, hy = p(a2); t = math.radians(a2) + (math.pi / 2 if a2 > a1 else -math.pi / 2)
    return P(f'M{x1:.1f} {y1:.1f} A{r} {r} 0 {big} {sw} {x2:.1f} {y2:.1f}', c, more) + head(hx, hy, t, f)
def zig(x1, y1, x2, y2):
    """Light: an orange zigzag arrow."""
    n = 6; dx, dy = (x2 - x1) / n, (y2 - y1) / n; L = math.hypot(dx, dy); ux, uy = -dy / L * 9, dx / L * 9
    pts = [(x1 + dx * k + (ux if k % 2 else -ux) * (0 < k < n - 1), y1 + dy * k + (uy if k % 2 else -uy) * (0 < k < n - 1)) for k in range(n)]
    return P('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts), 'ln', OR) + arrow(*pts[-1], x2, y2, 'ln', 'fen', OR)
def axes(x0, y0, w, h, xl, yl, gap=64, yg=24):
    return line((x0, y0 - h), (x0, y0), (x0 + w, y0), c='ln') + T(x0 + w / 2, y0 + gap, xl, '', 'middle') + at(x0 - yg, y0 - h / 2, T(0, 0, yl, '', 'middle'), -90)
def curve(f, x0, x1, n=80): return 'M' + ' L'.join(f'{x:.1f} {f(x):.1f}' for x in (x0 + (x1 - x0) * k / n for k in range(n + 1)))
def capt(k, n, s, last):
    """The caption of step k, at the upper right."""
    return on(T(640, 40, f'{k + 1}', 'b v', z=28) + wrap(680, 40, s.replace('₂', '_2_').replace('⁺', '^+^'), 32), k, 99 if last else k)

# ---- activation energy: the same reaction with and without an enzyme
b = axes(80, 440, 560, 400, 'Progress of the reaction', 'Free energy', 40)
up = lambda pk: f'M100 300 H200 C270 300 290 {pk} 340 {pk} C390 {pk} 430 380 500 380 H630'
b += pop(P(up(80), 'ln'), 0) + pop(P(up(200), 'lv'), .3)
b += T(110, 288, 'Reactants', 'mu', z=20) + T(500, 412, 'Products', 'mu', z=20)
b += P('M340 80 H690 M340 200 H680 M860 200 H880 M200 300 H880', 'th dash')
b += pop(darrow(690, 84, 296) + T(706, 170, '{m:E}_a_', 'b', z=28) + T(706, 202, 'without enzyme', z=20), .5)
b += pop(darrow(880, 204, 296, 'lv', 'fv') + T(896, 245, '{m:E}_a_', 'b v', z=28) + T(896, 277, 'with enzyme', z=20), .7)
b += pop(darrow(600, 304, 376) + T(612, 350, '{m:ΔG}', 'b', z=24), .9)
b += pop(lines(690, 400, ['The enzyme does not', 'change {m:ΔG}.']), .9)
save('activation', 'Energy diagram of one reaction with and without an enzyme', W, 520, b)

# ---- active site: fit, induced fit, products leave
def enzyme(cx, top, w, h, nt, nb, nd, allo=None):
    l, r = cx - w / 2, cx + w / 2
    bottom = f'L{r} {top + h} ' + (f'L{allo + 26} {top + h} A26 26 0 0 0 {allo - 26} {top + h} ' if allo else '') + f'L{l} {top + h} Z'
    return P(f'M{l} {top} L{cx - nt / 2} {top} L{cx - nb / 2} {top + nd} L{cx + nb / 2} {top + nd} L{cx + nt / 2} {top} L{r} {top} {bottom}', 'ft', EDGE)
half = lambda s: R(-36 if s < 0 else 0, -28, 36, 56, 'fi', 'rx="6"')
b = on(enzyme(300, 230, 360, 200, 124, 80, 58), 0, 0) + on(enzyme(300, 230, 360, 200, 76, 76, 58), 1, 1) + on(enzyme(300, 230, 360, 200, 124, 80, 58), 2)
b += T(300, 380, 'Enzyme', 'b', 'middle', 28) + T(234, 282, '+', 'b', 'middle', 44)
b += move(half(-1) + T(-18, 10, '−', 'b w', 'middle', 28), [(300, 110), (300, 260), (190, 120, -15)]) + move(half(1), [(300, 110), (300, 260), (410, 120, 15)])
b += on(T(350, 118, 'Substrate', 'mu', z=20), 0, 0) + on(T(300, 128, 'Products', 'mu', 'middle', 20), 2)
b += T(376, 214, 'Active site', 'mu', z=20)
for k, (h, t) in enumerate((('The substrate fits', ['Shape and charge must match.']), ('The site closes on it', ['This is induced fit.']), ('The products leave', ['The enzyme is not changed.', 'It can act again.']))):
    b += on(T(640, 120 + k * 120, f'{k + 1}  {h}', 'b', z=28) + lines(676, 156 + k * 120, t, 'v' if k == 2 else ''), k)
save('activesite', 'A substrate binds the active site, the site closes, and the products leave', W, 480, b, 2)

# ---- optimum: temperature and pH
def tfun(t): return .08 + .92 * (t / 40) ** 1.8 if t <= 40 else max(0, 1 - ((t - 40) / 14) ** 2)
b = axes(90, 400, 400, 320, 'Temperature (°C)', 'Rate') + axes(650, 400, 400, 320, 'pH', 'Rate')
b += ''.join(T(90 + t / 60 * 400, 428, str(t), 'mu', 'middle', 20) for t in (0, 20, 40, 60))
b += ''.join(T(650 + p / 14 * 400, 428, str(p), 'mu', 'middle', 20) for p in (0, 4, 7, 10, 14))
tc = 'M' + ' L'.join(f'{90 + t / 60 * 400:.1f} {400 - tfun(t) * 280:.1f}' for t in [k * .5 for k in range(109)])
pc = 'M' + ' L'.join(f'{650 + p / 14 * 400:.1f} {400 - math.exp(-((p - 7) / 1.6) ** 2) * 280:.1f}' for p in [k * .14 for k in range(101)])
b += pop(P(tc, 'lv'), .1) + pop(P(pc, 'lv'), .3)
b += P('M356.7 120 V400', 'th dash') + P('M850 120 V400', 'th dash') + T(356.7, 104, 'Optimum', 'b', 'middle', 20) + T(850, 104, 'Optimum', 'b', 'middle', 20)
b += T(110, 200, 'More collisions', '', z=20) + T(452, 300, 'Denatures', '', z=20) + T(1050, 40, 'Example data', 'mu', 'end', 20)
b += T(0, 506, 'Denaturation: hydrogen bonds break and the shape changes. It is sometimes reversible.', 'v', z=24)
save('optimum', 'Example curves of enzyme rate against temperature and against pH', W, 516, b)

# ---- inhibitors
b = ''
for cx, name, t1, t2 in ((270, 'Competitive', 'Takes the active site.', 'It is reversible or irreversible.'), (840, 'Noncompetitive', 'Binds an allosteric site.', 'The active site changes shape.')):
    top = 230
    b += T(cx, 40, name, 'b', 'middle', 28) + on(T(cx, 76, t1, '', 'middle') + T(cx, 106, t2, '', 'middle'), 1)
    if cx < 500:
        b += enzyme(cx, top, 300, 170, 64, 64, 48)
        b += move(R(-30, -23, 60, 46, 'fv', 'rx="23"'), [(cx + 110, top - 80), (cx, top + 25)])
    else:
        b += on(enzyme(cx, top, 300, 170, 64, 64, 48, cx + 70), 0, 0) + on(enzyme(cx, top, 300, 170, 64, 30, 40, cx + 70), 1)
        b += move(C(0, 0, 24, 'fv'), [(cx + 70, top + 240), (cx + 70, top + 170)])
    b += move(R(-30, -23, 60, 46, 'fi', 'rx="6"'), [(cx, top + 25), (cx - 110, top - 80)])
    b += on(T(cx - 110, top - 34, 'Cannot bind', 'b', 'middle', 20), 1)
b += legend(330, 500, [('fi', 'Substrate'), ('fv', 'Inhibitor')])
save('inhibit', 'A competitive inhibitor takes the active site, and a noncompetitive inhibitor changes its shape', W, 510, b, 1)

# ---- rate against substrate
X0, Y0, WW, HH = 100, 440, 600, 360
def mm(vmax, km): return lambda x: Y0 - vmax * ((x - X0) / WW * 20) / (km + (x - X0) / WW * 20) * 300
b = axes(X0, Y0, WW, HH, 'Substrate concentration', 'Rate')
b += P(f'M{X0} 140 H{X0 + WW}', 'th dash') + T(X0 + WW, 128, 'All active sites are busy', 'mu', 'end', 20)
b += on(P(curve(mm(1, 1), X0, X0 + WW), 'ln'), 0) + on(P(curve(mm(1, 5), X0, X0 + WW), 'lv'), 1) + on(P(curve(mm(.5, 1), X0, X0 + WW), 'ln dash'), 2)
key = [(0, 'ln', 'No inhibitor', ''), (1, 'lv', 'Competitive', 'More substrate gives the same maximum'), (2, 'ln dash', 'Noncompetitive', 'The maximum is lower')]
for k, c, n, t in key:
    y = 150 + k * 110
    b += on(P(f'M760 {y - 8} H820', c) + T(836, y, n, 'b') + (wrap(836, y + 32, t, 22, z=20) if t else ''), k)
b += T(W, 506, 'Example data', 'mu', 'end', 20)
save('rate', 'Example curves of rate against substrate, with and without inhibitors', W, 516, b, 2)

# ---- coupling: ATP pays for a reaction that needs energy
b = ''
b += pop(R(0, 70, 120, 60, 'fen', 'rx="8"') + T(60, 110, 'ATP', 'b w', 'middle', 28) + T(140, 110, '+ {w:H_2_O}', '', z=28) + arrow(300, 100, 390, 100) + T(410, 110, 'ADP + P_i_', '', z=28), 0)
b += pop(T(0, 170, 'Releases energy: {m:ΔG} = −7.3 kcal/mol', 'mu', z=20), .1)
b += pop(T(0, 330, 'A + B', '', z=28) + arrow(100, 320, 190, 320) + T(210, 330, 'AB', 'b', z=28) + T(0, 380, 'Needs energy: {m:ΔG} > 0', 'mu', z=20), .3)
b += pop(P('M330 205 Q 320 280 172 303', 'ln', 'style="stroke:var(--en);stroke-width:5"') + head(158, 305, math.atan2(25, -160), 'fen') + T(330, 262, 'Energy', 'b en', z=24), .5)
b += pop(lines(0, 450, ['Together the total {m:ΔG} < 0,', 'so both reactions go.'], 'v b'), .7)
cx, cy = 850, 250
b += pop(C(cx, cy, 120, 'cell') + ''.join(R(cx - 70 + i * 36, cy - 70 + j * 36, 22, 22, 'fv', 'rx="4"') for i in range(4) for j in range(4)), .2)
b += pop(arrow(620, 120, 735, 190, 'ln', 'fen', 'style="stroke:var(--en);stroke-width:5"') + T(620, 100, 'Energy in', 'b en'), .4)
b += pop(P('M968 220 q 12 -12 24 0 t 24 0 t 24 0', 'ln') + arrow(1040, 220, 1080, 220) + T(1100, 190, 'Heat out', 'b', 'end'), .6)
b += pop(lines(700, 430, ['Order needs a constant input', 'of energy. When the input', 'stops, the cell dies.']), .8)
save('coupling', 'ATP hydrolysis drives a reaction that needs energy, and a cell keeps order with energy input', W, 510, b)

# ---- respiration in four stages
S = [('1  Glycolysis', 'Cytosol', 'Glucose', ['2 pyruvate', '{e:2 ATP} (net)', '{e:2 NADH}']),
     ('2  Pyruvate', 'Matrix', '2 pyruvate', ['2 acetyl-CoA', '2 CO_2_', '{e:2 NADH}'], 'oxidation'),
     ('3  Krebs cycle', 'Matrix', '2 acetyl-CoA', ['4 CO_2_', '{e:2 ATP}', '{e:6 NADH}', '{e:2 FADH_2_}']),
     ('4  Electron', 'Inner membrane', '{e:NADH}, {e:FADH_2_}, O_2_', ['{w:H_2_O}', '{e:Most ATP}', '(about 90%)'], 'transport')]
b = ''
for k, s in enumerate(S):
    x = k * 286; n, place, uses, makes = s[:4]
    card = R(x, 0, 260, 470, 'ft') + T(x + 16, 40, n, 'b', z=28) + (T(x + 51, 76, s[4], 'b', z=28) if len(s) > 4 else '')
    card += T(x + 16, 120, place, 'mu') + line((x + 16, 140), (x + 244, 140), c='th')
    card += T(x + 16, 176, 'Uses', 'mu', z=20) + T(x + 16, 208, uses) + T(x + 16, 262, 'Makes', 'mu', z=20) + lines(x + 16, 296, makes, lh=36)
    b += on(card, k)
b += T(0, 504, 'Counts are for one glucose.', 'mu', z=20)
save('resp', 'The four stages of cellular respiration, with their places, inputs and outputs', W, 512, b, 3)

# ---- membranes with a chain
def membrane(): return R(0, 220, W, 80, 'ft') + P(f'M0 220 H{W} M0 300 H{W}', 'th')
def cplx(x, s): return R(x - 45, 190, 90, 140, 'box', 'rx="14"') + T(x, 268, s, 'b', 'middle', 24)
def synthase(x): return R(x - 22, 190, 44, 140, 'box', 'rx="10"') + line((x, 330), (x, 346)) + C(x, 390, 44, 'box') + T(x, 462, 'ATP synthase', 'mu', 'middle', 20)
HP = [(260, 95), (290, 155), (420, 110), (450, 165), (600, 100), (610, 155), (480, 60), (300, 45)]
def cloud(): return ''.join(T(x, y, 'H^+^', 'b', 'middle', 24) for x, y in HP)
def pump(x): return arrow(x + 34, 360, x + 34, 176)

# ---- electron transport chain
b = membrane() + T(0, 30, 'Intermembrane space', 'mu', z=20) + T(0, 500, 'Matrix', 'mu', z=20)
b += cplx(120, 'I') + cplx(240, 'II') + cplx(360, 'III') + cplx(520, 'IV') + synthase(820)
b += on(T(105, 425, '{e:NADH}', '', 'middle') + T(262, 425, '{e:FADH_2_}', '', 'middle') + P('M105 395 L105 232 L495 232 L495 340', 'ln', OR + ' stroke-width="4"') + P('M262 395 L262 232', 'ln', OR + ' stroke-width="4"') + arrow(495, 340, 495, 392, 'ln', 'fen', OR), 0)
b += on(pump(120) + pump(360) + pump(520) + cloud(), 1)
b += on(T(495, 425, 'O_2_ → {w:H_2_O}', 'b', 'middle'), 2)
b += on(arrow(820, 160, 820, 340, 'lv', 'fv') + T(800, 150, 'H^+^', 'b v', 'end') + T(880, 400, 'ADP + P_i_ → {e:ATP}', 'b'), 3)
for k, s in enumerate(('NADH and FADH₂ give electrons to the chain.', 'Complexes I, III and IV use the energy to pump H⁺ out of the matrix.', 'O₂ is the final electron acceptor. It makes water.', 'H⁺ flows back through ATP synthase and makes ATP: oxidative phosphorylation.')):
    b += capt(k, 4, s, k == 3)
save('etc', 'The electron transport chain pumps protons, and ATP synthase uses their flow back to make ATP', W, 510, b, 3)

# ---- light reactions
b = membrane() + T(0, 30, 'Thylakoid space', 'mu', z=20) + T(0, 500, 'Stroma', 'mu', z=20)
b += cplx(150, 'PSII') + cplx(340, 'Cyt') + cplx(520, 'PSI') + synthase(950)
b += on(zig(50, 440, 112, 338) + T(150, 160, '{w:H_2_O} → O_2_ + H^+^', 'b', 'middle') + P('M125 232 L485 232', 'ln', OR + ' stroke-width="4"') + head(497, 232, 0, 'fen'), 0)
b += on(pump(340) + cloud(), 1)
b += on(zig(420, 440, 478, 338) + P('M545 232 L545 340', 'ln', OR + ' stroke-width="4"') + arrow(545, 340, 590, 384, 'ln', 'fen', OR) + T(600, 410, 'NADP^+^ → {e:NADPH}', 'b'), 2)
b += on(arrow(950, 160, 950, 340, 'lv', 'fv') + T(930, 150, 'H^+^', 'b v', 'end') + T(1006, 400, 'ADP + P_i_', '', 'start', 20) + T(1006, 430, '→ {e:ATP}', 'b', 'start', 20), 3)
for k, s in enumerate(('Light energizes PSII. Water splits into O₂, H⁺ and electrons.', 'The electrons pass along the chain, which pumps H⁺ into the thylakoid space.', 'Light energizes PSI again. NADP⁺ is the final acceptor and makes NADPH.', 'H⁺ flows back through ATP synthase and makes ATP: photophosphorylation.')):
    b += capt(k, 4, s, k == 3)
save('light', 'The light reactions in the thylakoid membrane make ATP and NADPH', W, 510, b, 3)

# ---- Calvin cycle for 3 CO2
cx, cy, r = 440, 270, 180
def node(a, s):
    x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
    return R(x - 80, y - 27, 160, 54, 'box', 'rx="8"') + T(x, y + 8, s, 'b', 'middle')
b = on(arc(cx, cy, r, 238, 302) + T(cx, 52, '1  Fixation', 'b', 'middle', 28) + T(cx, 84, '3 CO_2_ in, by rubisco', '', 'middle'), 0)
b += on(arc(cx, cy, r, 358, 422) + T(630, 360, '2  Reduction', 'b', z=28) + T(666, 392, '{e:6 ATP}, {e:6 NADPH}'), 1)
b += on(arc(cx, cy, r, 118, 182) + T(250, 360, '3  Regeneration', 'b', 'end', 28) + T(250, 392, '{e:3 ATP}', '', 'end'), 2)
b += node(210, '3 RuBP') + node(330, '6 3-PGA') + node(90, '6 G3P')
b += on(arrow(522, 450, 680, 450, 'lv', 'fv') + T(692, 458, '1 G3P leaves, to make sugar', 'b v'), 3)
b += on(lines(830, 120, ['For 3 CO_2_:', '{e:9 ATP}', '{e:6 NADPH}', '1 G3P'], 'b', z=28, lh=40), 3)
b += T(W, 30, 'Stroma', 'mu', 'end', 20)
save('calvin', 'The Calvin cycle for three CO2: fixation, reduction and regeneration', W, 490, b, 3)

# ---- respiration and photosynthesis side by side
rows = [('Place of the chain', 'Inner mitochondrial membrane', 'Thylakoid membrane'),
        ('Electrons come from', '{e:NADH} and {e:FADH_2_}', '{w:H_2_O}, split by light'),
        ('Final electron acceptor', 'O_2_', 'NADP^+^'),
        ('H^+^ builds up in', 'Intermembrane space', 'Thylakoid space'),
        ('ATP is made by', 'Oxidative phosphorylation', 'Photophosphorylation')]
b = T(320, 36, 'Respiration', 'b', z=28) + T(730, 36, 'Photosynthesis', 'b', z=28)
for k, (a, c1, c2) in enumerate(rows):
    y = 60 + k * 70
    key = k == 2
    if key: b += R(0, y, W, 70, 'ft')
    b += line((0, y), (W, y), c='th') + T(0, y + 44, a, 'b' if not key else 'b v') + T(320, y + 44, c1, 'b v' if key else '', z=28 if key else 24) + T(730, y + 44, c2, 'b v' if key else '', z=28 if key else 24)
b += line((0, 410), (W, 410), c='th')
b += lines(0, 456, ['Prokaryotes put the chain in the plasma membrane. Cyanobacteria were the first', 'to make O_2_ by photosynthesis, and so they gave the air its oxygen.'], 'mu', z=20)
save('mirror', 'Respiration and photosynthesis compared row by row', W, 490, b)

# ---- leaf disks: floating disks against time
X0, Y0, WW, HH = 100, 420, 600, 340
def n(t): return 10 / (1 + math.exp(-(t - 11) / 1.8))
px = lambda t: X0 + t / 20 * WW; py = lambda v: Y0 - v / 10 * 300
b = axes(X0, Y0, WW, HH, 'Time (min)', 'Disks that float', 64, 52)
b += ''.join(T(px(t), Y0 + 28, str(t), 'mu', 'middle', 20) for t in (0, 5, 10, 15, 20)) + ''.join(T(X0 - 12, py(v) + 7, str(v), 'mu', 'end', 20) for v in (0, 5, 10))
b += pop(P(curve(lambda x: py(n((x - X0) / WW * 20)), X0, X0 + WW), 'lv'), .1)
b += ''.join(pop(C(px(t), py(round(n(t))), 7, 'fi'), .2 + t * .02) for t in range(0, 21, 2))
b += pop(P(f'M{X0} {py(5)} H{px(11)} V{Y0}', 'ln dash') + T(px(11) + 10, Y0 - 12, 'ET_50_', 'b v'), .7)
b += T(X0 + WW, 40, 'Example data, 10 disks', 'mu', 'end', 20)
b += pop(T(780, 120, 'ET_50_ = 11 min', 'b v', z=44) + lines(780, 180, ['The time when half', 'of the disks float.']) + lines(780, 280, ['Photosynthesis puts O_2_', 'into the leaf spaces,', 'so the disks rise.']) + lines(780, 410, ['A shorter ET_50_ means', 'a faster rate.'], 'b'), .9)
save('leafdisk', 'Example leaf disk data: floating disks against time, with the ET50 at 5 of 10 disks', W, 500, b)

# ---- fermentation: NAD+ comes back, so glycolysis goes on
def bx(x, y, w, s, c='box', tc='b'): return R(x, y, w, 60, c, 'rx="8"') + T(x + w / 2, y + 38, s, tc, 'middle')
b = bx(60, 40, 200, 'Glucose') + arrow(160, 100, 160, 296) + T(176, 190, 'Glycolysis', 'b') + T(176, 224, '{e:2 ATP}')
b += bx(60, 300, 200, '2 pyruvate')
b += pop(arc(470, 130, 60, 240, 120, 'ln', 'fi') + arc(470, 130, 60, 60, -60, 'ln', 'fi'), .2)
b += pop(T(470, 56, 'NAD^+^', 'b', 'middle') + T(470, 222, '{e:NADH}', 'b', 'middle') + T(400, 136, 'Glycolysis', 'mu', 'end', 20) + T(540, 136, 'Fermentation', 'mu', 'start', 20), .3)
b += pop(arrow(262, 322, 636, 252) + bx(640, 220, 320, 'Lactate', 'ft') + T(640, 312, 'Lactic acid: muscle cells, some bacteria', '', z=20), .5)
b += pop(arrow(262, 338, 636, 408) + bx(640, 380, 320, 'Ethanol + CO_2_', 'ft') + T(640, 472, 'Alcohol: yeast', '', z=20), .7)
b += pop(lines(60, 420, ['Fermentation makes no ATP.', 'It gives back NAD^+^, so', 'glycolysis goes on.'], 'v b'), .9)
save('ferment', 'Without oxygen, fermentation turns NADH back into NAD+ so that glycolysis continues', W, 500, b)
