"""Cells and Membranes. Blue is water, orange is energy (ATP), green is the key part."""
from fig import *
import math
W = 1118
INK = 'style="stroke:var(--ink);stroke-width:3"'
THIN = 'style="stroke:var(--ink);stroke-width:2"'
BLUE = 'style="stroke:var(--wa)"'

def barrow(x1, y1, x2, y2): return arrow(x1, y1, x2, y2, 'ln', 'fwa', BLUE)
def ribo(x, y, k=1): return at(x, y, C(0, -5, 7, 'fi') + C(0, 6, 5, 'fi'), k=k)
def head(x, y): return C(x, y, 10, 'fr', THIN)
def lipid(x, y, d, L=40):
    return head(x, y) + P(f'M{x - 4} {y + d * 10} l 0 {d * L}', 'ln', 'style="stroke-width:2"') + P(f'M{x + 4} {y + d * 10} l 0 {d * L}', 'ln', 'style="stroke-width:2"')
def bilayer(x0, x1, y0, y1, skip=(), skipin=(), step=28):
    """Heads at y0 (outer) and y1 (inner). skip: x ranges with no lipids; skipin: x values with no inner lipid."""
    s = ''; x = x0
    while x <= x1:
        if not any(a <= x <= b for a, b in skip):
            L = (y1 - y0) / 2 - 14
            s += lipid(x, y0, 1, L)
            if not any(abs(x - v) < step / 2 for v in skipin): s += lipid(x, y1, -1, L)
        x += step
    return s
def mito(x, y, k=1):
    s = '<ellipse rx="56" ry="30" class="ft" style="stroke:var(--ink);stroke-width:3"/>'
    s += P('M-40 0 q 6 -22 12 0 q 6 22 12 0 q 6 -22 12 0 q 6 22 12 0 q 6 -22 12 0 q 6 22 12 0 q 6 -22 12 0', '', 'style="fill:none;stroke:var(--en);stroke-width:3"')
    return at(x, y, s, k=k)
def mi(s): return f'<tspan class="m">{s}</tspan>'
def mr(s): return f'<tspan class="mr">{s}</tspan>'
def sub(s): return f'<tspan dy="9" class="sup m">{s}</tspan><tspan dy="-9">&#8203;</tspan>'
def eq(x, y, s, z=44, a='start'): return f'<text x="{x}" y="{y}" text-anchor="{a}" class="t{z}">{s}</text>'
def capsule(x, y, w, h, c, more=''): return R(x - w / 2, y - h / 2, w, h, c, f'rx="{h / 2:g}" {more}')

# ---- prokaryote and eukaryote
b = ''
b += pop(at(180, 0, T(200, 36, 'Prokaryote', 'b', 'middle', 28) + T(200, 70, '0.1 to 5 µm', 'mu', 'middle', 20)))
pro = capsule(200, 230, 300, 130, 'cell', INK) + capsule(200, 230, 284, 114, 'cell')
pro += P('M140 230 q 20 -40 40 0 t 40 0 t 40 0 q 10 30 -30 30 q -40 0 -60 -20', 'ln')
pro += ''.join(ribo(x, y) for x, y in ((90, 200), (120, 270), (300, 205), (280, 270), (250, 190), (110, 230)))
b += pop(at(180, 0, pro), .1)
b += pop(at(130, 0, T(700, 36, 'Eukaryote', 'b', 'middle', 28) + T(700, 70, '10 to 100 µm', 'mu', 'middle', 20)), .2)
eu = C(700, 245, 160, 'cell') + C(660, 230, 58, 'ft', INK) + C(660, 230, 50, 'ft', THIN) + C(668, 222, 14, 'fi')
eu += mito(780, 330, .8) + mito(790, 160, .7)
eu += P('M600 330 q 20 -14 40 0 t 40 0', 'ln') + P('M596 352 q 22 -14 44 0 t 44 0', 'ln')
eu += ''.join(ribo(x, y) for x, y in ((570, 230), (770, 250), (720, 380), (600, 160), (820, 230)))
b += pop(at(130, 0, eu), .3)
rows = [('DNA', 'In a nucleoid, no envelope', 'In a nucleus'), ('Ribosomes', 'Yes', 'Yes'), ('Membrane organelles', 'No', 'Yes')]
for k, (a, p, e) in enumerate(rows):
    y = 448 + k * 32
    b += pop(T(0, y, a, 'b') + T(380, y, p, '', 'middle') + T(830, y, e, 'b v' if k != 1 else '', 'middle'), .4 + k * .1)
save('prokeuk', 'A prokaryotic cell and a eukaryotic cell, with what each has', W, 520, b)

# ---- organelles: ten cards
def icon(n):
    if n == 'Nucleus': return C(0, 0, 46, 'ft', THIN) + C(0, 0, 40, 'ft', INK) + C(6, -6, 12, 'fi')
    if n == 'Ribosomes': return ribo(-24, 0, 1.6) + ribo(24, 0, 1.6)
    if n == 'Rough ER': return ''.join(P(f'M-60 {y} q 15 -12 30 0 t 30 0 t 30 0 t 30 0', 'ln') for y in (-18, 0, 18)) + ''.join(C(-60 + 10 * i, -27, 3, 'fi') for i in range(13))
    if n == 'Smooth ER': return ''.join(P(f'M-60 {y} q 15 -16 30 0 t 30 0 t 30 0 t 30 0', 'ln') for y in (-14, 10))
    if n == 'Golgi': return ''.join(P(f'M-50 {y} Q 0 {y - 22} 50 {y}', 'ln', 'style="stroke-width:7;stroke-linecap:round"') for y in (-10, 6, 22)) + C(62, -16, 7, 'fw', INK) + C(-62, -16, 7, 'fw', INK)
    if n == 'Vesicle': return C(0, 0, 26, 'fw', INK) + C(-6, -4, 4, 'fi') + C(8, 6, 4, 'fi')
    if n == 'Lysosome': return C(0, 0, 32, 'ft', INK) + ''.join(C(x, y, 5, 'fv') for x, y in ((-12, -8), (10, -12), (0, 10), (14, 10)))
    if n == 'Mitochondrion': return mito(0, 0)
    if n == 'Peroxisome': return C(0, 0, 30, 'fw', INK) + R(-10, -10, 20, 20, 'fr', THIN)
    if n == 'Vacuole': return '<path d="M-56 -20 Q-50 -36 0 -34 Q 56 -32 56 0 Q 56 34 0 32 Q-56 30-56 0 Z" style="fill:var(--wa);fill-opacity:.25;stroke:var(--ink);stroke-width:3"/>'
cards = [('Nucleus', ['Holds the DNA']), ('Ribosomes', ['Make proteins,', 'free or on the ER']), ('Rough ER', ['Folds proteins', 'for export']),
         ('Smooth ER', ['Makes lipids,', 'breaks down toxins']), ('Golgi', ['Modifies, sorts', 'and ships proteins']), ('Vesicle', ['Carries material', 'between parts']),
         ('Lysosome', ['Digests with', 'enzymes']), ('Mitochondrion', ['Makes {e:ATP}']), ('Peroxisome', ['Breaks down', 'fatty acids']), ('Vacuole', ['Stores {w:water}', 'and materials'])]
b = ''
cw, gap, ch = 208, 19, 244
for k, (n, job) in enumerate(cards):
    x, y = (k % 5) * (cw + gap), (k // 5) * (ch + 22)
    b += pop(R(x, y, cw, ch, 'ft') + at(x + cw / 2, y + 78, icon(n)) + T(x + cw / 2, y + 168, n, 'b', 'middle', 24) + lines(x + cw / 2, y + 200, job, '', 'middle', 20, 26), k * .06)
save('organelles', 'Ten organelles of a eukaryotic cell, each with its main job', W, 2 * ch + 22, b)

# ---- plant and animal cells
b = ''
b += pop(T(170, 30, 'Plant cell', 'b', 'middle', 28))
pl = R(20, 60, 300, 340, 'fv', 'rx="14"') + R(34, 74, 272, 312, 'cell', 'rx="8"')
pl += '<rect x="90" y="110" width="200" height="230" rx="40" style="fill:var(--wa);fill-opacity:.18;stroke:var(--second);stroke-width:4"/>'
pl += C(70, 300, 28, 'ft', INK) + C(74, 296, 8, 'fi')
for x, y in ((62, 120), (62, 200), (270, 364)):
    pl += at(x, y, '<ellipse rx="22" ry="12" class="fv"/>' + P('M-12 0 h24 M-12 -5 h24 M-12 5 h24', '', 'style="stroke:#fff;stroke-width:1.5"'))
b += pop(pl, .1)
labs = [(80, 'Cell wall', '(cellulose)', (320, 80)), (180, 'Central vacuole', '', (290, 180)), (300, 'Chloroplast', '', (84, 200))]
for y, a, a2, (px, py) in labs:
    pass
b += pop(line((320, 92), (340, 92), c='th') + T(348, 100, 'Cell wall', 'b v') + T(348, 128, 'of cellulose', '', z=20)
         + line((290, 200), (340, 200), c='th') + T(348, 208, 'Central vacuole', 'b v')
         + line((292, 364), (340, 364), c='th') + T(348, 372, 'Chloroplasts', 'b v'), .3)
b += pop(T(720, 30, 'Animal cell', 'b', 'middle', 28), .2)
an = '<path d="M580 230 Q 575 90 720 80 Q 870 76 862 220 Q 868 380 720 384 Q 580 386 580 230 Z" class="cell" style="stroke:var(--ink);stroke-width:3"/>'
an += C(700, 230, 44, 'ft', INK) + C(706, 224, 10, 'fi') + mito(790, 320, .7)
an += C(650, 330, 18, 'fv') + C(800, 140, 16, 'fv')
an += R(612, 150, 36, 12, 'fv') + R(656, 122, 12, 36, 'fv')
b += pop(an, .3)
b += pop(line((816, 140), (880, 140), c='th') + T(888, 148, 'Lysosomes', 'b v') 
         + line((662, 120), (662, 100), (880, 100), c='th') + T(888, 108, 'Centrioles', 'b v'), .45)
b += pop(R(0, 452, 18, 18, 'fv') + T(28, 468, 'Only in this kind of cell', z=20) + T(1118, 468, 'Both: nucleus, mitochondria, ER, Golgi', 'mu', 'end', 20), .6)
save('plantanimal', 'A plant cell and an animal cell, with the parts that only one of them has', W, 480, b)

# ---- endomembrane path of a secreted protein
b = ''
b += P('M0 70 A 150 150 0 0 1 0 370', 'ft', INK) + T(30, 228, 'Nucleus', 'b', z=20)
er = ''
for k, y in enumerate((150, 220, 290)):
    er += P(f'M180 {y} q 25 -22 50 0 t 50 0 t 50 0 t 50 0', '', 'style="fill:none;stroke:var(--ink);stroke-width:16;stroke-linecap:round"')
    er += P(f'M180 {y} q 25 -22 50 0 t 50 0 t 50 0 t 50 0', '', 'style="fill:none;stroke:var(--cell);stroke-width:10;stroke-linecap:round"')
    er += ''.join(ribo(180 + 20 * i, y - 13 + 4 * math.sin(i * 1.3), .8) for i in range(0, 11, 2))
b += er + T(280, 350, 'Rough ER', 'b', 'middle')
go = ''.join(P(f'M600 {y} Q 650 {y - 34} 700 {y}', '', 'style="fill:none;stroke:var(--ink);stroke-width:14;stroke-linecap:round"') for y in (170, 205, 240, 275))
b += go + T(650, 350, 'Golgi', 'b', 'middle')
b += R(950, 20, 16, 360, 'fr', THIN) + T(958, 410, 'Plasma membrane', 'b', 'middle') + T(1118, 50, 'Outside', 'mu', 'end', 20) + T(920, 50, 'Cytosol', 'mu', 'end', 20)
ves = [(400, 220, 0, 0), (480, 220, 0, 1), (600, 220, 0, 0), (820, 220, 0, 1), (950, 220, 0, 0), (950, 220, 0, 0)]
b += move(C(0, 0, 26, 'fw', INK), ves)
prot = [(300, 222), (480, 220), (650, 220), (820, 220), (1040, 220), (1040, 220)]
b += move(C(0, 0, 11, 'fv'), prot)
b += move(C(10, -10, 6, 'fi'), [(300, 222, 0, 0), (480, 220, 0, 0)] + prot[2:])
b += on(C(300, 211, 16, '', 'style="fill:none;stroke:var(--second);stroke-width:4"'), 0, 0)
b += on(ribo(800, 90, 1.2) + ''.join(C(820 + 14 * i, 98 - 6 * (i % 2), 6, 'fi') for i in range(4)) + T(800, 140, 'Free ribosome', 'b', 'middle', 20), 5)
S = [('Bound ribosome', 'It makes the protein into the rough ER.'), ('Vesicle', 'A vesicle carries the protein to the Golgi.'),
     ('Golgi', 'The Golgi modifies the protein and sorts it.'), ('Vesicle', 'A new vesicle carries it to the membrane.'),
     ('Exocytosis', 'The vesicle fuses, and the protein leaves the cell.'), ('Free ribosome', 'It makes a protein that stays in the cytosol.')]
for k, (n, t) in enumerate(S):
    b += on(T(0, 470, n, 'b v', z=28) + T(260, 470, t), k, 99 if k == 5 else k)
save('endomembrane', 'The path of a secreted protein through the endomembrane system', W, 490, b, 5)

# ---- endosymbiosis
def bact(c, inner):
    return capsule(0, 0, 84, 42, c) + inner
mitob = bact('fen', '<ellipse rx="12" ry="9" style="fill:none;stroke:#fff;stroke-width:2.5"/>')
cyan = bact('fv', P('M-26 -6 h52 M-26 6 h52', '', 'style="stroke:#fff;stroke-width:2"') + '<ellipse cx="22" rx="0" ry="0"/>')
b = C(270, 236, 200, 'cell', INK) + C(200, 236, 52, 'ft', INK) + C(206, 230, 12, 'fi')
b += move(bact('fen', '<ellipse rx="12" ry="9" style="fill:none;stroke:#fff;stroke-width:2.5"/>'), [(570, 90), (370, 150)])
b += on(capsule(370, 150, 100, 58, '', 'style="fill:none;stroke:var(--ink);stroke-width:3"'), 1)
b += move(cyan, [(570, 420, 0, 0), (570, 420, 0, 0), (570, 420), (360, 350)])
b += on(capsule(360, 350, 100, 58, '', 'style="fill:none;stroke:var(--ink);stroke-width:3"'), 3)
S = [('An aerobic bacterium', 'meets a large host cell'), ('The host engulfs it', 'in a piece of its membrane'),
     ('It becomes a mitochondrion.', 'Later, a cyanobacterium arrives'), ('It becomes a chloroplast', 'in the line of plants and algae')]
for k, (a, c) in enumerate(S):
    b += on(T(0, 484, a, 'b', z=24) + T(0, 512, c, '', z=24), k, 99 if k == 3 else k)
b += T(690, 70, 'Evidence', 'b v', z=28)
ev = [('Two membranes', 'The inner one is from the bacterium'), ('Circular DNA', 'Like the DNA of bacteria'), ('Own ribosomes', 'Similar to bacterial ribosomes'), ('Division by fission', 'They divide on their own')]
for k, (a, c) in enumerate(ev):
    y = 140 + k * 92
    b += pop(C(700, y - 8, 10, 'fv') + T(726, y, a, 'b') + T(726, y + 30, c, 'mu', z=20), .2 + k * .12)
save('endosymbiosis', 'A host cell engulfs bacteria that become mitochondria and chloroplasts', W, 520, b, 3)

# ---- surface area to volume
def cube(x, y, a):
    """Front face with its lower left corner at (x, y)."""
    o, u = a * .45, a * .32
    return (R(x, y - a, a, a, 'ft', THIN) + P(f'M{x} {y - a} l {o:g} {-u:g} l {a} 0 l {-o:g} {u:g} Z', 'fw', THIN)
            + P(f'M{x + a} {y} l {o:g} {-u:g} l 0 {-a} l {-o:g} {u:g} Z', 'fr', THIN))
b = ''
cols = [(1, 330), (2, 540), (3, 780)]
rows = [('Side', mi('s')), ('Surface area', mr('6') + mi('s') + '<tspan dy="-9" class="sup mr">2</tspan>'), ('Volume', mi('s') + '<tspan dy="-9" class="sup mr">3</tspan>'), ('Surface ÷ volume', '')]
for k, (n, f) in enumerate(rows):
    y = 300 + k * 44
    b += T(0, y, n, 'b' if k == 3 else '') + (eq(200, y, f, 24) if f else '')
for k, (s, x) in enumerate(cols):
    a = 50 * s
    vals = [s, 6 * s * s, s ** 3, 6 // s]
    b += pop(cube(x - a / 2, 240, a) + ''.join(T(x, 300 + i * 44, str(v), 'b v' if i == 3 else '', 'middle', 28 if i == 3 else 24) for i, v in enumerate(vals)), k * .2)
mv = P('M930 300 L930 250 ' + ' '.join(f'L{x} 250 L{x} 192 A 12 12 0 0 1 {x + 24} 192 L{x + 24} 250' for x in (944, 980, 1016, 1052)) + ' L1110 250 L1110 300 Z', 'cell', INK)
b += pop(mv + T(1020, 340, 'Folds and', 'b', 'middle', 20) + T(1020, 366, 'microvilli add', 'b', 'middle', 20) + T(1020, 392, 'surface', 'b', 'middle', 20), .7)
save('savol', 'Three cubes: the ratio of surface area to volume falls as the cube grows', W, 440, b)

# ---- fluid mosaic
b = ''
Y0, Y1 = 200, 310
b += bilayer(40, 1080, Y0, Y1, skip=((300, 362), (690, 750)), skipin=(880,))
b += R(296, 166, 72, 178, 'fv', 'rx="24"')
b += R(690, 170, 26, 170, 'fv', 'rx="10"') + R(724, 170, 26, 170, 'fv', 'rx="10"')
b += '<ellipse cx="560" cy="344" rx="44" ry="22" class="fv"/>'
b += R(873, 258, 14, 40, 'fi', 'rx="4"') + R(467, 214, 14, 40, 'fi', 'rx="4"')
chain = lambda x, y: ''.join(C(x + dx, y - 14 * i, 7, 'fw', THIN) for i, dx in enumerate((0, -8, 6, -4)))
b += chain(332, 152) + chain(124, 176)
top = [(124, 'Glycolipid', 'Recognition', 118), (332, 'Glycoprotein', 'Recognition', 96), (544, 'Phospholipid', 'Barrier to ions', 188), (720, 'Channel', 'Passage for ions', 166)]
for x, a, c, y2 in top:
    x = 544 if a == 'Phospholipid' else x
    b += line((x, 92), (x, y2 - 2), c='th') + T(x, 48, a, 'b', 'middle') + T(x, 76, c, '', 'middle', 20)
bot = [(332, 'Integral protein', 'Transport, receptors', 346), (560, 'Peripheral protein', 'Support, enzymes', 368), (880, 'Cholesterol', 'Keeps fluidity steady', 300)]
for x, a, c, y2 in bot:
    b += line((x, y2 + 2), (x, 404), c='th') + T(x, 434, a, 'b', 'middle') + T(x, 462, c, '', 'middle', 20)
b += T(1118, 178, 'Outside', 'mu', 'end', 20) + T(1118, 352, 'Cytoplasm', 'mu', 'end', 20)
save('mosaic', 'The fluid mosaic model of the plasma membrane, with the role of each part', W, 476, b)

# ---- permeability
b = ''
Y0, Y1 = 230, 310
b += bilayer(20, 1100, Y0, Y1, skip=((738, 782), (878, 922), (1018, 1062)))
b += T(220, 34, 'Through the bilayer', 'b', 'middle', 28) + T(840, 34, 'Through a protein', 'b', 'middle', 28)
b += line((540, 20), (540, 480), c='th dash')
for k, (x, n, c, w, lab) in enumerate(((90, 'O_2_', '', 5, 'Fast'), (220, 'CO_2_', '', 5, 'Fast'), (350, 'H_2_O', 'w', 2, 'Slow'))):
    head_ = 'fwa' if c else 'fi'
    st = f'style="stroke-width:{w}' + (';stroke:var(--wa)"' if c else '"')
    b += pop(T(x, 120, n, 'b wa' if c else 'b', 'middle', 28) + arrow(x, 140, x, 400, 'ln', head_, st) + T(x, 440, lab, '', 'middle', 20), k * .15)
b += pop(T(620, 120, 'Na^+^', 'b', 'middle', 28) + arrow(620, 140, 620, 206, 'ln', 'fi') + line((596, 216), (644, 216), c='ln', more='style="stroke-width:5"') + T(620, 440, 'Blocked', '', 'middle', 20), .5)
b += R(736, 214, 48, 112, 'fv', 'rx="16"')
b += R(876, 214, 14, 112, 'fv', 'rx="6"') + R(910, 214, 14, 112, 'fv', 'rx="6"')
b += R(1016, 214, 14, 112, 'fv', 'rx="6"') + R(1050, 214, 14, 112, 'fv', 'rx="6"')
b += pop(T(760, 120, 'Glucose', 'b', 'middle', 28) + arrow(760, 140, 760, 400, 'ln', 'fi') + T(760, 440, 'Carrier', '', 'middle', 20), .65)
b += pop(T(900, 120, 'H_2_O', 'b wa', 'middle', 28) + arrow(900, 140, 900, 400, 'ln', 'fwa', 'style="stroke:var(--wa);stroke-width:6"') + T(900, 440, 'Aquaporin', '', 'middle', 20), .8)
b += pop(T(1040, 120, 'K^+^', 'b', 'middle', 28) + arrow(1040, 140, 1040, 400, 'ln', 'fi') + T(1040, 440, 'Channel', '', 'middle', 20), .95)
b += T(220, 480, 'Small, nonpolar', 'b v', 'middle') + T(840, 480, 'Ions, large polar molecules', 'b v', 'middle')
save('permeable', 'What crosses the lipid bilayer alone, and what needs a protein', W, 490, b)

# ---- transport
b = ''
Y0, Y1 = 230, 300
b += bilayer(14, 1104, Y0, Y1, skip=((370, 450), (600, 680), (900, 990)))
b += T(0, 210, 'Outside', 'mu', z=20) + T(0, 340, 'Cytoplasm', 'mu', z=20)
b += T(380, 34, 'Passive: down the gradient, no energy', 'b', 'middle', 28)
b += line((790, 20), (790, 470), c='th dash')
def dots(cx, y, n, c='fi', r=7, open_=False):
    pts = [(cx - 40 + 26 * (i % 4), y + 26 * (i // 4)) for i in range(n)]
    return ''.join(C(x, yy, r, 'fw' if open_ else c, INK if open_ else '') for x, yy in pts)
b += pop(dots(200, 80, 8) + dots(200, 340, 2) + arrow(199, 160, 199, 390, 'lv', 'fv', 'style="stroke-width:4"') + T(200, 430, 'Simple diffusion', 'b', 'middle') + T(200, 458, 'O_2_, CO_2_', '', 'middle', 20))
b += R(380, 222, 22, 86, 'fv', 'rx="8"') + R(418, 222, 22, 86, 'fv', 'rx="8"')
b += pop(dots(410, 80, 8) + dots(410, 340, 2) + arrow(410, 160, 410, 390, 'lv', 'fv', 'style="stroke-width:4"') + T(410, 430, 'Channel', 'b', 'middle') + T(410, 458, 'Ions, water', '', 'middle', 20), .15)
b += R(606, 216, 68, 98, 'fv', 'rx="26"')
b += pop(dots(640, 80, 8, r=9) + dots(640, 340, 2, r=9) + arrow(640, 160, 640, 390, 'lv', 'fv', 'style="stroke-width:4"') + T(640, 430, 'Carrier', 'b', 'middle') + T(640, 458, 'Glucose', '', 'middle', 20), .3)
pump = T(955, 34, 'Active: against it', 'b', 'middle', 28)
pump += R(906, 212, 98, 106, 'fv', 'rx="20"')
pump += dots(865, 80, 8) + C(1080, 90, 7, 'fw', INK)
pump += C(825, 360, 7, 'fi') + ''.join(C(x, y, 7, 'fw', INK) for x, y in ((1060, 350), (1086, 350), (1060, 376), (1086, 376), (1073, 402)))
pump += arrow(935, 340, 935, 150, 'ln', 'fi', 'style="stroke-width:4"') + arrow(975, 150, 975, 340, 'ln', 'fi', 'style="stroke-width:4"')
pump += T(925, 150, '3 Na^+^ out', 'b', 'end', 20) + T(985, 150, '2 K^+^ in', 'b', 'start', 20)
pump += T(955, 380, '{e:ATP}', '', 'middle', 24) + T(955, 430, 'Na^+^/K^+^ pump', 'b', 'middle') + T(955, 458, 'One ATP each cycle', '', 'middle', 20)
b += on(pump, 1)
save('transport', 'Passive transport down a gradient, and the sodium-potassium pump against gradients', W, 472, b, 1)

# ---- bulk transport
b = ''
MY = 230
def pocket(cx, r=52, depth=74):
    return f'L{cx - r} {MY} Q {cx - r} {MY + depth} {cx} {MY + depth} Q {cx + r} {MY + depth} {cx + r} {MY}'
xs = [140, 419, 698, 977]
b += P(f'M0 {MY} ' + ' '.join(pocket(x) for x in xs) + f' L1118 {MY}', '', 'style="fill:none;stroke:var(--ink);stroke-width:5"')
b += T(0, MY - 14, 'Outside', 'mu', z=20)
b += T(419, 34, 'Endocytosis: into the cell', 'b', 'middle', 28) + line((20, 52), (818, 52), c='th')
b += T(977, 34, 'Exocytosis: out', 'b', 'middle', 28) + line((860, 52), (1100, 52), c='th')
ves = lambda x, s, r=40: C(x, 380, r, 'cell', INK) + s
b += pop(C(140, 250, 30, 'fi') + arrow(140, 312, 140, 330) + ves(140, C(140, 380, 26, 'fi')) + T(140, 460, 'Phagocytosis', 'b', 'middle') + T(140, 488, 'Large particles', '', 'middle', 20))
fl = lambda x, y: ''.join(C(x + dx, y + dy, 5, 'fwa') for dx, dy in ((-14, -6), (8, -10), (-4, 8), (14, 6)))
b += pop(fl(419, 150) + fl(419, 270) + arrow(419, 312, 419, 330) + ves(419, fl(419, 380), 34) + T(419, 460, 'Pinocytosis', 'b', 'middle') + T(419, 488, 'Fluid and solutes', '', 'middle', 20), .15)
rec = ''
for a in (-60, -30, 0, 30, 60):
    r = math.radians(a + 90); x, y = 698 + 52 * math.cos(r) * (1 if abs(a) < 60 else 1), MY + 22 + 40 * math.sin(r)
    rec += at(x, y, P('M0 0 l0 -14 M0 -14 l-7 -9 M0 -14 l7 -9', '', 'style="stroke:var(--second);stroke-width:4;fill:none"'))
b += pop(rec + ''.join(C(x, y, 6, 'fi') for x, y in ((668, 150), (712, 132), (740, 168), (690, 262), (716, 266))) + arrow(698, 312, 698, 330) + ves(698, ''.join(C(698 + dx, 380 + dy, 6, 'fi') for dx, dy in ((-12, -6), (10, -8), (0, 12)))) + T(698, 460, 'Receptor-mediated', 'b', 'middle') + T(698, 488, 'Specific molecules', '', 'middle', 20), .3)
b += pop(ves(977, ''.join(C(977 + dx, 380 + dy, 7, 'fv') for dx, dy in ((-12, -6), (12, -4), (0, 14)))) + arrow(977, 334, 977, 312) + ''.join(C(977 + dx, 150 + dy, 7, 'fv') for dx, dy in ((-20, 0), (10, -14), (16, 16))) + arrow(977, 226, 977, 186) + T(977, 460, 'Exocytosis', 'b', 'middle') + T(977, 488, 'Releases the contents', '', 'middle', 20), .45)
save('bulk', 'Three kinds of endocytosis and exocytosis', W, 500, b)

# ---- tonicity
b = ''
cx = [400, 660, 920]
heads = [('Hypotonic', 'Less solute outside'), ('Isotonic', 'The same'), ('Hypertonic', 'More solute outside')]
for x, (a, c) in zip(cx, heads): b += T(x, 30, a, 'b', 'middle', 28) + T(x, 58, c, 'mu', 'middle', 20)
b += T(0, 175, 'Animal cell', 'b', z=28) + T(0, 385, 'Plant cell', 'b', z=28)
A = 160
def ins(x, y, d):
    """Water arrows: d = 1 in, -1 out, 0 both."""
    s = ''
    for sx in (-1, 1):
        a, c = x + sx * 112, x + sx * 80
        if d == 1: s += barrow(a, y, c, y)
        elif d == -1: s += barrow(c, y, a, y)
        else: s += barrow(a, y - 10, c, y - 10) + barrow(c, y + 10, a, y + 10)
    return s
crenate = 'M' + ' L'.join(f'{400 + 920 - 400 + (44 + 6 * (k % 2)) * math.cos(k * math.pi / 9):.1f} {A + (44 + 6 * (k % 2)) * math.sin(k * math.pi / 9):.1f}' for k in range(18)) + ' Z'
b += pop(C(400, A, 64, 'cell', INK) + ins(400, A, 1) + T(400, 262, 'Swells, may burst', '', 'middle', 20))
b += pop('<ellipse cx="660" cy="160" rx="58" ry="46" class="cell" style="stroke:var(--ink);stroke-width:3"/>' + ins(660, A, 0) + T(660, 262, 'Normal', '', 'middle', 20), .1)
b += pop(P(crenate, 'cell', INK) + ins(920, A, -1) + T(920, 262, 'Shrivels', '', 'middle', 20), .2)
PY = 375
def plant(x, w):
    s = R(x - 60, PY - 60, 120, 120, 'fw', 'style="stroke:var(--second);stroke-width:7"')
    s += f'<rect x="{x - w / 2:g}" y="{PY - w / 2:g}" width="{w:g}" height="{w:g}" rx="{max(6, (120 - w) / 2 + 6):g}" style="fill:var(--wa);fill-opacity:.2;stroke:var(--ink);stroke-width:3"/>'
    return s
b += pop(plant(400, 112) + ins(400, PY, 1) + T(400, 472, 'Turgid: firm, normal', '', 'middle', 20), .3)
b += pop(plant(660, 96) + ins(660, PY, 0) + T(660, 472, 'Flaccid: limp', '', 'middle', 20), .4)
b += pop(plant(920, 62) + ins(920, PY, -1) + T(920, 472, 'Plasmolyzed', '', 'middle', 20), .5)
b += barrow(0, 500, 40, 500) + T(50, 506, '{w:Water} moves', '', z=20)
save('tonicity', 'Animal and plant cells in hypotonic, isotonic and hypertonic solutions', W, 516, b)

# ---- water potential
PSI = mi('Ψ')
b = ''
b += pop(eq(0, 70, PSI + mr(' = ') + PSI + sub('s') + mr(' + ') + PSI + sub('p')))
b += pop(eq(0, 150, PSI + sub('s') + mr(' = −') + mi('iCRT')), .15)
defs = [(PSI + sub('s'), 'Solute potential'), (PSI + sub('p'), 'Pressure potential, 0 in an open cup'), (mi('i'), 'Ionization constant, 1 for sucrose'),
        (mi('C'), 'Molar concentration'), (mi('R'), 'Pressure constant, 0.0831 L·bar/(mol·K)'), (mi('T'), 'Temperature in kelvin, °C + 273')]
for k, (s, t) in enumerate(defs):
    y = 218 + k * 42
    b += pop(eq(0, y, s, 28) + T(70, y, t), .3 + k * .08)
bx = R(660, 120, 200, 230, 'fw', INK) + R(664, 180, 192, 166, '', 'style="fill:var(--wa);fill-opacity:.18"')
by = R(900, 120, 200, 230, 'fw', INK) + R(904, 180, 192, 166, '', 'style="fill:var(--wa);fill-opacity:.18"') + ''.join(C(930 + 36 * (i % 4), 254 + 38 * (i // 4), 8, 'fi') for i in range(12))
b += pop(bx + by + line((880, 110), (880, 360), c='ln dash') + T(760, 96, 'Pure water', 'b', 'middle') + T(1000, 96, 'Solution', 'b', 'middle')
         + eq(760, 410, PSI + mr(' = 0'), 28, 'middle') + eq(1000, 410, PSI + mr(' < 0'), 28, 'middle'), .4)
b += pop(arrow(800, 212, 960, 212, 'ln', 'fwa', 'style="stroke:var(--wa);stroke-width:6"') + T(790, 219, 'Water', 'b wa', 'end', 20), .7)
save('potential', 'The water potential equation, and water moving from pure water into a solution', W, 430, b)
