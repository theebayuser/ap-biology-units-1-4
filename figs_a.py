"""Molecules (Unit 1). Blue is water, orange is energy, green is the result or the key part."""
from fig import *
import math
W = 1118

def rot(px, py, deg):
    a = math.radians(deg); return px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
def hpos(x, y, r, k, i):
    """Center of hydrogen i (0 is the left one, 1 the right one) of water(x, y, k, r)."""
    px, py = rot((-36.4, 36.4)[i] * k, 28.2 * k, r); return x + px, y + py
def hb(x1, y1, x2, y2, r1, r2):
    """A hydrogen bond: green dashes from the edge of one atom to the edge of the other."""
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return line((x1 + ux * (r1 + 4), y1 + uy * (r1 + 4)), (x2 - ux * (r2 + 4), y2 - uy * (r2 + 4)), c='lv dash')
def card(x, y, w, title, text, n=34, d=0):
    """A text card with a green bar at the left. Title 28, text 24."""
    return pop(R(x, y, 8, 96, 'fv') + T(x + 28, y + 34, title, 'b', z=28) + wrap(x + 28, y + 72, text, n), d)

# ---- hydrogen bonds: four neighbors around one water molecule
k = 1.0; cx, cy = 270, 230
b = water(cx, cy, k)
mol = []
for i in (0, 1):  # the center gives its two hydrogens to two neighbors
    hx, hy = hpos(cx, cy, 0, k, i); ux, uy = (hx - cx) / math.hypot(hx - cx, hy - cy), (hy - cy) / math.hypot(hx - cx, hy - cy)
    ox, oy = hx + ux * 120, hy + uy * 120
    mol.append((ox, oy, (52, -52)[i], hb(hx, hy, ox, oy, 21, 35)))
for i, ang in ((1, -130), (0, -50)):  # two neighbors give a hydrogen to the oxygen of the center
    a = math.radians(ang); hx, hy = cx + math.cos(a) * 125, cy + math.sin(a) * 125
    r = math.degrees(math.atan2(cy - hy, cx - hx)) - (37.75 if i == 1 else 142.25)
    px, py = hpos(0, 0, r, k, i); ox, oy = hx - px, hy - py
    mol.append((ox, oy, r, hb(hx, hy, cx, cy, 21, 35), (ox, oy, r)))
for j, m in enumerate(mol):
    b += pop(water(m[0], m[1], k, m[2]), .15 + j * .1) + pop(m[3], .6 + j * .1)
b += pop(line((170, 470), (220, 470), c='lv dash') + T(234, 477, 'Hydrogen bond', z=20), .9)
for j, (t, s) in enumerate((('Cohesion', 'Water molecules stick together.'), ('Adhesion', 'Water sticks to polar surfaces.'), ('Surface tension', 'The surface resists breaking.'))):
    b += card(660, 60 + j * 140, 440, t, s, d=.3 + j * .2)
save('hbond', 'Hydrogen bonds between water molecules, and cohesion, adhesion and surface tension', W, 490, b)

# ---- transpiration: a plant with a column of water in the xylem
b = ''
b += R(0, 400, 470, 100, 'ft')  # soil
b += P('M170 130 C 60 60 40 -10 170 20 C 300 -10 280 60 170 130 Z', 'fv', 'style="opacity:.25"') + P('M170 130 C 60 60 40 -10 170 20 C 300 -10 280 60 170 130 Z', 'ln')
b += P('M330 160 C 440 110 470 40 360 40 C 300 40 300 110 330 160 Z', 'fv', 'style="opacity:.25"') + P('M330 160 C 440 110 470 40 360 40 C 300 40 300 110 330 160 Z', 'ln')
b += line((215, 130), (215, 470), c='ln') + line((255, 160), (255, 470), c='ln') + line((215, 130), (170, 130)) + line((255, 160), (330, 160))
for x1, y1, x2, y2 in ((215, 470, 150, 495), (255, 470, 330, 495), (235, 470, 235, 500)): b += line((x1, y1), (x2, y2))
ys = list(range(178, 470, 26))
chain = ''.join(C(235, y, 8, 'fwa') for y in ys) + ''.join(line((235, y + 9), (235, y + 17), c='lv') for y in ys[:-1])
b += chain
for x, y in ((140, 96), (190, 96)): b += C(x, y, 8, 'fwa')
b += C(360, 110, 8, 'fwa') + C(380, 80, 8, 'fwa') + C(440, 150, 8, 'fwa') + C(470, 175, 8, 'fwa') + arrow(400, 140, 470, 200, 'ln', 'fi')
b += f'<g>{C(110, 440, 8, "fwa")}{C(380, 450, 8, "fwa")}{C(300, 470, 8, "fwa")}</g>'
L = [((438, 128), (540, 60), 'Water evaporates from the leaf through stomata.'),
     ((243, 240), (540, 190), 'Cohesion: each molecule pulls the next one up.'),
     ((258, 330), (540, 310), 'Adhesion: water clings to the xylem walls.'),
     ((330, 450), (540, 430), 'Roots take up water from soil.')]
for kk, (pt, (tx, ty), s) in enumerate(L):
    b += on(line(pt, (tx - 14, ty - 8), c='th') + C(pt[0], pt[1], 5, 'fi') + T(tx, ty - 8 + 8, str(kk + 1), 'b v', z=28) + wrap(tx + 34, ty, s, 32), kk)
b += on(T(540, 500, 'The lab measures the water that a plant loses in a set time.', 'mu', z=20), 3)
save('xylem', 'Water moves up a plant from the roots to the leaves', W, 520, b, 3)

# ---- dehydration synthesis and hydrolysis
def mono(name):
    return R(0, 0, 160, 100, 'ft', 'rx="14" style="stroke:var(--ink);stroke-width:3"') + T(80, 60, name, 'b', 'middle', 24)
def end(s, a): return T(0, 0, s, 'b', a, 24)
b = ''
b += move(mono('Monomer') + T(-8, 58, 'HO', 'b', 'end'), [(130, 120), (210, 120), (130, 120)])
b += move(mono('Monomer') + T(168, 58, 'H', 'b'), [(440, 120), (390, 120), (440, 120)])
b += move(T(0, 0, 'H', 'b'), [(298, 178), (298, 178, 0, 0), (298, 178)])
b += move(T(0, 0, 'HO', 'b', 'end'), [(432, 178), (432, 178, 0, 0), (432, 178)])
b += on(line((370, 170), (390, 170), c='lv', more='style="stroke-width:8"') + T(380, 104, 'Covalent bond', 'v', 'middle', 20), 1, 1)
b += on(water(380, 330, .8), 1, 2)
b += on(arrow(380, 232, 380, 286, 'ln', 'fi'), 1, 1) + on(arrow(380, 286, 380, 232, 'ln', 'fi'), 2, 2)
b += on(T(430, 340, 'H_2_O leaves', z=24), 1, 1) + on(T(430, 340, 'H_2_O is added', z=24), 2, 2)
S = [('Two monomers', 'Each end has H or OH.'), ('Dehydration synthesis', 'One water molecule leaves for each new bond.'), ('Hydrolysis', 'One water molecule breaks each bond.')]
for kk, (t, s) in enumerate(S):
    b += on(T(700, 150, t, 'b v', z=28) + wrap(700, 196, s, 28), kk, kk)
save('polymer', 'Two monomers join and lose water, then water splits them again', W, 400, b, 2)

# ---- the four macromolecules
cols = [(0, 'Molecule'), (220, 'Monomer'), (450, 'Bond'), (680, 'Main job'), (920, 'Example')]
rows = [('Carbohydrates', 'Monosaccharide', 'Glycosidic', 'Energy, structure', 'Starch, cellulose'),
        ('Lipids', 'Glycerol and fatty acids', 'Ester', 'Stored energy, membranes', 'Fat, phospholipid'),
        ('Proteins', 'Amino acid', 'Peptide', 'Enzymes, transport', 'Hemoglobin'),
        ('Nucleic acids', 'Nucleotide', 'Phosphodiester', 'Genetic information', 'DNA, RNA')]
b = ''.join(T(x, 28, t, 'mu', z=20) for x, t in cols) + line((0, 46), (W, 46), c='th')
for r, row in enumerate(rows):
    y = 92 + r * 104; s = ''
    for (x, _), (c, v) in zip(cols, enumerate(row)):
        n = (16, 15, 16, 16, 14)[c]
        s += wrap(x, y, v, n, 'b' if c == 0 else ('b v' if c == 2 else ''), z=24)
    if r == 1: s += T(0, y + 32, 'Not a true polymer', 'mu', z=20)
    b += pop(s + line((0, y + 58), (W, y + 58), c='th'), .1 + r * .15)
save('macro', 'The monomer, bond, job and an example of each macromolecule', W, 470, b)

# ---- R groups: nonpolar inside, polar and charged outside
def rg(x, y, kind):
    if kind == 'n': return C(x, y, 16, 'fi')
    if kind == 'p': return C(x, y, 16, 'fv')
    return C(x, y, 16, 'fv') + T(x, y + 8, kind, 'w b', 'middle', 24)
b = ''
for j, (kind, t, s) in enumerate((('n', 'Nonpolar', 'Carbon and hydrogen, as in valine'), ('p', 'Polar', 'An OH or NH group, as in serine'), ('+', 'Charged', 'A + or − charge, as in lysine'))):
    y = 60 + j * 120
    b += pop(rg(20, y, kind) + T(56, y + 10, t, 'b', z=28) + T(56, y + 50, s, z=24), .1 + j * .15)
b += pop(wrap(0, 420, 'Nonpolar R groups fold inside, away from water. Polar and charged R groups face the water.', 40, z=24), .6)
ox, oy = 820, 250
pts = []
for kk in range(36):
    a = kk / 36 * 2 * math.pi; r = 140 + 22 * math.sin(5 * a) + 8 * math.sin(11 * a)
    pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
b += pop(P('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', 'ft', 'style="stroke:var(--ink);stroke-width:3;stroke-linejoin:round"'), .2)
for x, y in ((-40, -30), (30, -45), (0, 20), (-50, 50), (55, 35), (10, -100)[:2]):
    b += pop(rg(ox + x, oy + y, 'n'), .45)
for kk, kind in enumerate('p+p−pp+p'):
    a = kk / 8 * 2 * math.pi + .3; b += pop(rg(ox + 118 * math.cos(a), oy + 118 * math.sin(a), kind), .55 + kk * .04)
for kk in range(10):
    a = kk / 10 * 2 * math.pi + .1; b += pop(water(ox + 215 * math.cos(a), oy + 215 * math.sin(a), .34, kk * 37), .8)
save('rgroups', 'Nonpolar R groups inside a folded protein, polar and charged R groups at its surface', W, 510, b)

# ---- four levels of protein structure, one for each step
def beads(pts, r=11, c='ft'):
    return P('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts), 'ln') + ''.join(C(x, y, r, c, 'style="stroke:var(--ink);stroke-width:2"') for x, y in pts)
cw = 280
prim = beads([(30 + kk * 30, 130 + (8 if kk % 2 else -8)) for kk in range(8)])
helix = P('M40 40 ' + ' '.join(f'Q {60 + kk * 40} {20 if kk % 2 == 0 else 100} {80 + kk * 40} 60' for kk in range(0)) , 'ln')
hx = 'M40 30 ' + ' '.join(f'C {40 + 40 * kk + 30} 30, {40 + 40 * kk + 30} 90, {40 + 40 * kk + 10} 90 C {40 + 40 * kk - 10} 90, {40 + 40 * kk + 10} 30, {80 + 40 * kk} 30' for kk in range(4))
sec = P(hx, 'ln') + P('M40 150 L70 190 L100 150 L130 190 L160 150 L190 190 L220 150', 'ln') + P('M40 215 L70 255 L100 215 L130 255 L160 215 L190 255 L220 215', 'ln')
sec += ''.join(line((x, 190 + 5), (x, 215 - 5), c='lv dash') for x in (70, 130, 190)) + T(240, 66, '{m:α}', 'b', z=28) + T(240, 210, '{m:β}', 'b', z=28)
fold = 'M30 140 C 20 40, 120 30, 140 90 C 160 150, 60 170, 90 210 C 120 250, 230 230, 220 160 C 210 90, 150 60, 200 40 C 240 25, 250 90, 240 120'
ter = P(fold, 'ln', 'style="stroke-width:5"') + line((92, 120), (150, 150), c='lv dash') + line((175, 200), (205, 120), c='lv dash')
def blob(x, y, c): return at(x, y, P('M-55 0 C -55 -45, 0 -60, 30 -40 C 60 -20, 60 30, 30 45 C 0 60, -55 45, -55 0 Z', c, 'style="stroke:var(--ink);stroke-width:3"'))
qua = blob(75, 75, 'ft') + blob(195, 75, 'fv') + blob(75, 195, 'fv') + blob(195, 195, 'ft')
lv = [('Primary', prim, 'Peptide bonds', 'The order of amino acids'),
      ('Secondary', sec, 'Hydrogen bonds in the backbone', '{m:α} helix and {m:β} sheet'),
      ('Tertiary', ter, 'R group interactions', 'Hydrogen, ionic, hydrophobic, disulfide'),
      ('Quaternary', qua, 'The same interactions', 'Between two or more chains, as in hemoglobin')]
b = ''
for kk, (t, pic, bond, more) in enumerate(lv):
    x = kk * cw
    b += on(at(x, 0, pic) + T(x + 10, 320, t, 'b', z=28) + wrap(x + 10, 362, bond, 20, 'v b') + wrap(x + 10, 430, more, 21, 'mu', z=20), kk)
save('protein', 'The four levels of protein structure and the bonds at each level', W, 500, b, 3)

# ---- lipids: straight and bent tails, and a phospholipid
def tail(x, y, n=14, kink=None, turn=35):
    """A fatty acid tail of n carbons that goes down. At carbon `kink` the tail turns by 30 degrees (a cis double bond)."""
    pts = [(x, y)]; ang = 90
    for kk in range(1, n):
        if kink and kk == kink: ang += turn
        a = math.radians(ang + (25 if kk % 2 else -25)); px, py = pts[-1]; pts.append((px + 18 * math.cos(a), py + 18 * math.sin(a)))
    s = P('M' + ' L'.join(f'{px:.1f} {py:.1f}' for px, py in pts), 'ln')
    if kink:
        (x1, y1), (x2, y2) = pts[kink - 1], pts[kink]; dx, dy = -(y2 - y1) / 18 * 7, (x2 - x1) / 18 * 7
        s += line((x1 + dx, y1 + dy), (x2 + dx, y2 + dy), c='lv', more='style="stroke-width:4"')
    return s
b = ''
b += pop(''.join(tail(60 + kk * 40, 70) for kk in range(3)) + C(140, 60, 0), .1)
b += pop(T(0, 24, 'Saturated', 'b', z=28) + wrap(0, 370, 'No double bonds. Straight tails pack tightly, so the fat is solid, as in butter.', 30), .2)
b += pop(''.join(tail(440 + kk * 60, 70, kink=6) for kk in range(3)), .3)
b += pop(T(400, 24, 'Unsaturated', 'b', z=28) + wrap(400, 370, 'A {v:cis double bond} bends the tail. Bent tails cannot pack, so the fat is liquid, as in olive oil.', 28), .4)
hx0, hy0 = 940, 92
b += pop(C(hx0, hy0, 34, 'fv') + T(hx0, hy0 + 8, '−', 'w b', 'middle', 28) + tail(hx0 - 18, hy0 + 40, 12) + tail(hx0 + 18, hy0 + 40, 12, kink=5, turn=-35), .5)
b += pop(T(800, 24, 'Phospholipid', 'b', z=28) + T(800, 370, 'Head: hydrophilic', 'v b') + T(800, 404, 'Tails: hydrophobic', 'b') + wrap(800, 446, 'So phospholipids form a bilayer in water.', 24, 'mu', z=20), .6)
save('lipids', 'Saturated and unsaturated fatty acids, and a phospholipid', W, 500, b)

# ---- nucleic acids: a nucleotide, a short piece of DNA, and DNA against RNA
def sugar(x, y, c='fv'):
    pts = [(x + 26 * math.cos(math.radians(-90 + 72 * kk)), y + 26 * math.sin(math.radians(-90 + 72 * kk))) for kk in range(5)]
    return P('M' + ' L'.join(f'{px:.1f} {py:.1f}' for px, py in pts) + ' Z', c, 'style="stroke:var(--ink);stroke-width:2"')
b = ''
b += pop(line((60, 110), (130, 150)) + line((130, 150), (200, 150)) + C(60, 110, 26, 'fi') + T(60, 118, 'P', 'w b', 'middle', 24) + sugar(130, 150) + R(200, 126, 52, 48, 'ft', 'style="stroke:var(--ink);stroke-width:2"') + T(226, 158, 'A', 'b', 'middle', 24), .1)
b += pop(T(60, 70, 'Phosphate', '', 'middle', 20) + T(100, 214, 'Sugar', z=20) + T(200, 214, 'Base', z=20) + T(0, 290, 'Nucleotide', 'b', z=28) + wrap(0, 330, 'A 5-carbon sugar. Its 5′ carbon holds the phosphate.', 28, z=20), .2)
pairs = [('A', 'T', 2), ('G', 'C', 3), ('T', 'A', 2), ('C', 'G', 3)]
lx, rx, y0 = 390, 600, 90
s = line((lx, y0 - 30), (lx, y0 + 3 * 80 + 30)) + line((rx, y0 - 30), (rx, y0 + 3 * 80 + 30))
for kk, (l, r, nb) in enumerate(pairs):
    y = y0 + kk * 80
    s += R(lx + 8, y - 22, 64, 44, 'ft', 'style="stroke:var(--ink);stroke-width:2"') + T(lx + 40, y + 8, l, 'b', 'middle') + R(rx - 72, y - 22, 64, 44, 'ft', 'style="stroke:var(--ink);stroke-width:2"') + T(rx - 40, y + 8, r, 'b', 'middle')
    s += ''.join(line((lx + 80, y - 12 + g * 24 / max(nb - 1, 1)), (rx - 80, y - 12 + g * 24 / max(nb - 1, 1)), c='lv') for g in range(nb))
s += T(lx, y0 - 44, '5′', 'b', 'middle', 24) + T(lx, y0 + 3 * 80 + 62, '3′', 'b', 'middle', 24) + T(rx, y0 - 44, '3′', 'b', 'middle', 24) + T(rx, y0 + 3 * 80 + 62, '5′', 'b', 'middle', 24)
s += arrow(lx - 30, y0 - 10, lx - 30, y0 + 230) + arrow(rx + 30, y0 + 230, rx + 30, y0 - 10)
b += pop(s, .35) + pop(wrap(330, 450, 'Antiparallel strands. A pairs with T by 2 hydrogen bonds, G with C by 3.', 36, z=20), .5)
tb = [('', 'DNA', 'RNA'), ('Sugar', 'Deoxyribose', 'Ribose'), ('Bases', 'A, T, G, C', 'A, U, G, C'), ('Strands', '2', '1')]
t = ''
for kk, (a, d1, d2) in enumerate(tb):
    y = 90 + kk * 80; c = 'b' if kk == 0 else ''
    t += T(700, y, a, 'mu', z=20) + T(800, y, d1, c) + T(980, y, d2, c) + (line((700, y + 26), (W, y + 26), c='th') if kk < 3 else '')
b += pop(t, .6)
save('nucleic', 'A nucleotide, a short antiparallel piece of DNA, and DNA compared with RNA', W, 510, b)
