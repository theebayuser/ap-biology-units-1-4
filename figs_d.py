"""Signals and Cell cycle (Unit 4). Green is the active form, the response or the key part. Orange is ATP. Ink is everything else."""
from fig import *
import math
W = 1118

def box(x, y, w, h, ss, c='box', tc='', z=24):
    """A box with lines of text centered in both directions."""
    lh = z * 1.25; y0 = y + h / 2 - (len(ss) - 1) * lh / 2 + z * .35
    return R(x, y, w, h, c) + ''.join(T(x + w / 2, y0 + k * lh, s, tc, 'middle', z) for k, s in enumerate(ss))
def blunt(x1, y1, x2, y2, c='ln'):
    """A line that ends in a flat bar: blocks."""
    a = math.atan2(y2 - y1, x2 - x1); u, v = 16 * math.sin(a), -16 * math.cos(a)
    return line((x1, y1), (x2, y2), c=c) + P(f'M{x2 + u:.1f} {y2 + v:.1f} L{x2 - u:.1f} {y2 - v:.1f}', c, 'style="stroke-width:5"')
def lig(x, y, c='fi'): return P(f'M{x - 14:g} {y - 10:g} L{x + 14:g} {y - 10:g} L{x:g} {y + 12:g} Z', c)
def membrane(x1, x2, y, h=40): return R(x1, y, x2 - x1, h, 'ft') + line((x1, y), (x2, y), c='th') + line((x1, y + h), (x2, y + h), c='th')
def phos(x, y): return C(x, y, 11, 'fen') + T(x, y + 7, 'P', 'w b', 'middle', 20)

# ---- distance: contact, local, far
b = ''
cx = (186, 559, 932)
# direct contact: two cells that touch, with channels between them
s = R(70, 80, 116, 150, 'cell', 'rx="22"') + R(186, 80, 116, 150, 'cell', 'rx="22"')
s += ''.join(R(178, y, 16, 22, 'fv', 'rx="4"') for y in (110, 145, 180))
b += pop(s, 0)
b += pop(T(cx[0], 300, 'Direct contact', 'b', 'middle', 28) + lines(cx[0], 345, ['Gap junctions,', 'plasmodesmata,', 'surface molecules'], '', 'middle'), .1)
# local: one cell releases a signal to its neighbors
s = C(470, 155, 52, 'cell') + C(640, 100, 40, 'cell bad') + C(645, 215, 40, 'cell bad')
for x, y in ((540, 120), (560, 160), (535, 190), (585, 135), (590, 185)): s += lig(x, y)
b += pop(s, .3)
b += pop(T(cx[1], 300, 'Local', 'b', 'middle', 28) + lines(cx[1], 345, ['Paracrine and', 'synaptic signals'], '', 'middle'), .4)
# long distance: a hormone travels in the blood
s = C(790, 100, 42, 'cell') + R(760, 168, 340, 50, 'ft', 'rx="25"') + C(1060, 100, 40, 'cell bad')
s += lig(830, 150) + ''.join(lig(x, 193) for x in (870, 930, 990)) + lig(1030, 150)
s += T(930, 248, 'Blood vessel', 'mu', 'middle', 20)
b += pop(s, .6)
b += pop(T(cx[2], 300, 'Long distance', 'b', 'middle', 28) + lines(cx[2], 345, ['Hormones travel', 'in the blood'], '', 'middle'), .7)
b += lig(300, 434) + T(324, 441, 'Signal', z=20) + R(430, 423, 16, 22, 'fv', 'rx="4"') + T(456, 441, 'Channel', z=20) + R(580, 423, 36, 22, 'cell bad', 'rx="8"') + T(626, 441, 'Target cell', z=20)
save('distance', 'Three distances for cell signals: direct contact, local and long distance', W, 450, b)

# ---- stages: reception, shape change, transduction, response
b = membrane(30, 640, 150)
b += T(420, 130, 'Outside the cell', 'mu', z=20) + T(420, 232, 'Inside the cell', 'mu', z=20)
b += R(170, 110, 60, 120, 'box', 'rx="10"')                       # receptor, part outside and part in the membrane
b += R(170, 196, 60, 70, 'box', 'rx="10"') + on(R(170, 196, 60, 70, 'fv', 'rx="10"'), 1)  # intracellular domain turns green
b += P('M183 110 L200 132 L217 110 Z', 'fw')                       # the binding site
b += move(lig(0, 0), [(200, 50, 0, 1), (200, 122, 0, 1)])
b += T(250, 100, 'Receptor', '', 'start', 20)
relay = [(330, 330), (440, 330), (550, 330)]
b += arrow(215, 270, 318, 318)
for k, (x, y) in enumerate(relay):
    b += C(x, y, 26, 'fr') + on(C(x, y, 26, 'fv'), 2)
    if k: b += arrow(x - 84, y, x - 30, y)
b += T(440, 385, 'Relay molecules', '', 'middle', 20)
b += arrow(576, 330, 600, 390) + R(520, 395, 120, 40, 'fr', 'rx="8"') + on(R(520, 395, 120, 40, 'fv', 'rx="8"'), 3) + T(580, 423, 'Response', 'b', 'middle', 20) + on(T(580, 423, 'Response', 'w b', 'middle', 20), 3)
S = [('Reception', 'A ligand binds a receptor that matches its shape.'), ('Shape change', 'The part of the receptor inside the cell changes shape.'),
     ('Transduction', 'Relay molecules pass the signal on and often make it larger.'), ('Response', 'Gene expression, secretion, growth or apoptosis.')]
tx = ''
for k, (n, t) in enumerate(S):
    tx += on(T(720, 70, n, 'b v', z=44) + wrap(720, 125, t, 26) + R(k * 279.5, 460, 273, 14, 'fv'), k, 99 if k == 3 else k)
bar = ''.join(R(k * 279.5, 460, 273, 14, 'fr') for k in range(4)) + ''.join(T(a * 279.5, 500, s, 'b', z=20) for a, s in ((0, 'Reception'), (1, 'Shape change'), (2, 'Transduction'), (3, 'Response')))
save('stages', 'A ligand binds a receptor, relay molecules pass the signal on, and the cell responds', W, 510, b + bar + tx, 3)

# ---- cascade: each kinase activates many of the next
b = T(1098, 30, 'Example numbers', 'mu', 'end', 20)
b += pop(C(480, 70, 24, 'fv') + phos(500, 52) + T(40, 78, 'Kinase 1', 'b') + T(820, 78, '1 active', 'b'), 0)
row2 = [(480 - 207 + 46 * k, 190) for k in range(10)]
s = ''.join(line((480, 94), (x, y - 18), c='th') for x, y in row2)
s += ''.join(C(x, y, 16, 'fv') for x, y in row2) + T(40, 198, 'Kinase 2', 'b') + T(820, 198, '10 active', 'b')
b += pop(s, .35)
s = ''
for k, (x, y) in enumerate(row2):
    for j in (0, 1): s += line((x, y + 16), (x - 11.5 + 23 * j, 282), c='th')
for r in range(5):
    for c in range(20): s += C(480 - 218.5 + 23 * c, 290 + 22 * r, 8, 'fv')
s += T(40, 348, 'Kinase 3', 'b') + T(820, 348, '100 active', 'b')
b += pop(s, .7)
b += pop(T(40, 440, 'Each kinase adds a phosphate from {e:ATP} to the next.', z=24) + T(40, 476, 'Phosphatases remove the phosphate and stop the signal.', z=24), 1)
save('cascade', 'A phosphorylation cascade: one active kinase activates 10, and they activate 100', W, 490, b)

# ---- camp: G protein pathway and ligand-gated channel
b = T(20, 36, 'G protein-coupled receptor', 'b', z=28)
b += membrane(20, 680, 140)
b += pop(R(65, 112, 50, 96, 'box', 'rx="10"') + lig(90, 92, 'fi') + T(90, 236, 'Receptor', '', 'middle', 20), 0)
b += pop(arrow(118, 200, 170, 214) + '<ellipse cx="215" cy="218" rx="42" ry="24" class="fv"/>' + T(215, 226, 'G', 'w b', 'middle', 24) + T(215, 272, 'G protein', '', 'middle', 20), .25)
b += pop(arrow(258, 212, 312, 196) + R(318, 112, 64, 96, 'box', 'rx="10"') + T(350, 96, 'Adenylyl cyclase', '', 'middle', 20), .5)
b += pop(arrow(350, 212, 350, 266) + T(350, 302, '{e:ATP} → cAMP', 'b', 'middle', 28) + T(350, 334, 'Second messenger', 'mu', 'middle', 20), .75)
b += pop(arrow(450, 294, 488, 294) + R(494, 268, 186, 52, 'fv', 'rx="8"') + T(587, 302, 'Protein kinase A', 'w b', 'middle', 20), 1)
b += pop(arrow(587, 324, 587, 370) + T(587, 402, 'Response', 'b', 'middle', 24), 1.2)
# ligand-gated ion channel: closed, then open
b += T(760, 36, 'Ligand-gated channel', 'b', z=28)
b += membrane(760, 1100, 140)
def chan(x, gap, s=''):
    return R(x - gap / 2 - 34, 112, 34, 96, 'box', 'rx="8"') + R(x + gap / 2, 112, 34, 96, 'box', 'rx="8"') + s
b += pop(chan(850, 0) + T(850, 250, 'Closed', 'b', 'middle', 24), 0)
op = lig(1010 - 30, 100) + C(1010, 80, 8, 'fi') + C(1010, 160, 8, 'fi') + C(1010, 236, 8, 'fi') + arrow(1040, 70, 1040, 240, 'th', 'fr')
b += pop(chan(1010, 30, op) + T(1010, 284, 'Open', 'b', 'middle', 24), .5)
b += T(780, 360, 'The ligand binds the channel.', z=20) + T(780, 388, 'Ions change the cell at once.', z=20)
save('camp', 'A G protein pathway makes cAMP, and a ligand-gated ion channel opens', W, 420, b)

# ---- doubleneg: inhibit the inhibitor
b = ''
def node(x, y, s, c='box', tc=''): return box(x - 100, y - 32, 200, 64, [s], c, tc)
rows = ((80, [('Signal', None)], True), (210, [('Inhibitor 1', 'b'), ('Signal', None)], False), (340, [('Inhibitor 2', 'b'), ('Inhibitor 1', 'b'), ('Signal', None)], True))
for k, (y, items, ok) in enumerate(rows):
    xs = [620 - 250 * (len(items) - 1 - j) for j in range(len(items))]
    s = ''
    for j, ((n, kind), x) in enumerate(zip(items, xs)):
        s += node(x, y, n)
        if j < len(items) - 1: s += blunt(x + 100, y, xs[j + 1] - 108, y)
    end = node(950, y, 'Response', 'fv', 'w b') if ok else node(950, y, 'No response', 'fr', 'b')
    s += arrow(720, y, 842, y) + end
    b += pop(s, .35 * k)
b += line((40, 428), (90, 428)) + arrow(40, 428, 90, 428) + T(100, 435, 'activates', z=20) + blunt(240, 428, 290, 428) + T(306, 435, 'blocks', z=20)
save('doubleneg', 'A signal gives a response; an inhibitor blocks it; a second inhibitor that blocks the first gives the response again', W, 445, b)

# ---- feedback: negative and positive
b = T(20, 36, 'Negative feedback', 'b', z=28) + T(620, 36, 'Positive feedback', 'b', z=28)
b += box(140, 215, 280, 60, ['Normal blood glucose'], 'ft', 'b')
neg = arrow(400, 230, 470, 150) + T(486, 140, 'High', 'b') + arrow(470, 110, 380, 82) + lines(280, 72, ['Pancreas releases', 'insulin'], '', 'middle', 20)
neg += arrow(180, 82, 90, 110) + lines(40, 140, ['Cells take', 'in glucose'], '', 'start', 20) + arrow(90, 175, 158, 228)
neg += arrow(400, 260, 470, 340) + T(486, 362, 'Low', 'b') + arrow(470, 380, 380, 408) + lines(280, 410, ['Pancreas releases', 'glucagon'], '', 'middle', 20)
neg += arrow(180, 408, 90, 380) + lines(40, 340, ['Liver releases', 'glucose'], '', 'start', 20) + arrow(90, 312, 158, 262)
b += pop(neg, .2)
ring = ''
pts = [('Ripe fruit makes', 'ethylene gas'), ('Nearby fruit', 'detect it'), ('They ripen and', 'make ethylene'), ('More ethylene,', 'more ripe fruit')]
cx2, cy2, r = 860, 270, 100
for k, (a, c) in enumerate(pts):
    ang = math.radians(-90 + 90 * k)
    lx, ly, anc = [(cx2, cy2 - r - 62, 'middle'), (cx2 + r + 20, cy2 - 8, 'start'), (cx2, cy2 + r + 40, 'middle'), (cx2 - r - 20, cy2 - 8, 'end')][k]
    ring += lines(lx, ly, [a, c], '', anc, 20)
    a0, a1 = math.radians(-90 + 90 * k + 18), math.radians(-90 + 90 * (k + 1) - 18)
    x0, y0, x1, y1 = cx2 + r * math.cos(a0), cy2 + r * math.sin(a0), cx2 + r * math.cos(a1), cy2 + r * math.sin(a1)
    ring += P(f'M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}', 'lv')
    tx_, ty_ = -math.sin(a1), math.cos(a1)
    ring += P(f'M{x1 + 14 * tx_:.1f} {y1 + 14 * ty_:.1f} L{x1 - 8 * ty_:.1f} {y1 + 8 * tx_:.1f} L{x1 + 8 * ty_:.1f} {y1 - 8 * tx_:.1f} Z', 'fv')
ring += T(cx2, cy2 + 8, 'Grows', 'b v', 'middle', 28)
b += pop(ring, .5)
save('feedback', 'Negative feedback returns blood glucose to normal; positive feedback makes fruit ripen faster and faster', W, 470, b)

# ---- examples: five systems
b = T(20, 30, 'System', 'mu', z=20) + T(320, 30, 'Signal', 'mu', z=20) + T(640, 30, 'Response', 'mu', z=20)
E = [('Plant hormones', 'Auxin, ethylene', 'Growth toward light, ripening'),
     ('Feedback', 'Insulin, glucagon', 'Blood glucose returns to normal'),
     ('Immune system', 'Antigen on B or T cells', 'Antibodies, or infected cells die'),
     ('Endocrine system', 'Epinephrine', 'Liver cells release glucose'),
     ('Neurons', 'Neurotransmitter', 'An action potential starts')]
for k, (a, s1, s2) in enumerate(E):
    y = 50 + 84 * k
    b += pop(line((20, y), (1098, y), c='th') + T(20, y + 48, a, 'b') + T(320, y + 48, s1) + T(640, y + 48, s2), .15 * k)
b += line((20, 470), (1098, 470), c='th')
save('examples', 'Five systems: plant hormones, feedback, immune system, endocrine system and neurons', W, 480, b)

# ---- quorum: bacteria sense their density
def bug(x, y, rot=0, c='cell'): return at(x, y, R(-26, -11, 52, 22, c, 'rx="11"'), rot)
b = ''
s = R(20, 60, 250, 300, 'fw', 'style="stroke:var(--rule);stroke-width:2"') + T(145, 40, 'Few cells', 'b', 'middle', 24)
for x, y, r in ((80, 140, 20), (190, 230, -30), (110, 300, 60)): s += bug(x, y, r)
for x, y in ((150, 120), (60, 230), (220, 320)): s += C(x, y, 5, 'fi')
s += T(145, 395, 'Genes off', 'b', 'middle', 24)
b += pop(s, 0)
s = R(300, 60, 250, 300, 'fw', 'style="stroke:var(--rule);stroke-width:2"') + T(425, 40, 'Many cells', 'b', 'middle', 24)
import random
rnd = random.Random(4)
for i in range(4):
    for j in range(4): s += bug(340 + 58 * i + rnd.randint(-6, 6), 100 + 72 * j + rnd.randint(-8, 8), rnd.choice((0, 30, -30, 60, -60, 90)), 'fv')
for i in range(26): s += C(315 + rnd.random() * 220, 75 + rnd.random() * 270, 5, 'fi')
s += T(425, 395, 'Genes on: light', 'b v', 'middle', 24)
b += pop(s, .4)
b += C(32, 440, 5, 'fi') + T(46, 447, 'Autoinducer molecule', z=20)
# chart
x0, y0, x1, y1 = 680, 340, 1080, 70
ch = line((x0, y1 - 10), (x0, y0), (x1 + 10, y0)) + T(x0, 46, 'Autoinducer', '', 'middle', 20) + T((x0 + x1) / 2, 380, 'Number of cells', '', 'middle', 20)
thr = 190
ch += R(971, y1, x1 - 971, y0 - y1, 'ft') + T(1026, 290, 'Genes', 'b v', 'middle', 24) + T(1026, 318, 'on', 'b v', 'middle', 24)
ch += line((x0, thr), (x1, thr), c='th dash') + T(x0 + 10, thr - 10, 'Threshold', '', 'start', 20)
pts = ' '.join(f'{x0 + t * (x1 - x0):.1f},{y0 - (y0 - y1 - 20) * t ** 1.6:.1f}' for t in [i / 40 for i in range(41)])
ch += f'<polyline points="{pts}" class="ln draw" pathLength="1"/>'
ch += T(x1, 420, 'Example curve', 'mu', 'end', 20)
b += pop(ch, .8)
save('quorum', 'Bacteria release autoinducer; when many cells make the concentration pass a threshold, genes switch on', W, 455, b)

# ---- cycle: the wheel with checkpoints and G0
cxc, cyc, ro, ri = 300, 255, 200, 128
def pt(a, r): return cxc + r * math.sin(math.radians(a)), cyc - r * math.cos(math.radians(a))
def sector(a0, a1, c):
    p0, p1, p2, p3 = pt(a0, ro), pt(a1, ro), pt(a1, ri), pt(a0, ri); big = 1 if a1 - a0 > 180 else 0
    return P(f'M{p0[0]:.1f} {p0[1]:.1f} A{ro} {ro} 0 {big} 1 {p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} A{ri} {ri} 0 {big} 0 {p3[0]:.1f} {p3[1]:.1f} Z', c, 'style="stroke:var(--ground);stroke-width:4"')
PH = [(0, 44, 'M', 'Mitosis', 'fv', 'w'), (40, 180, 'G1', 'Growth', 'ft', ''), (180, 288, 'S', 'DNA copied', 'ft', ''), (288, 360, 'G2', 'Prepares', 'ft', '')]
b = ''
for a0, a1, n, d, c, tc in PH:
    b += sector(a0, a1, c)
    mx, my = pt((a0 + a1) / 2, (ro + ri) / 2)
    if n == 'M': mx, my = pt(13, (ro + ri) / 2); b += T(mx, my + 9, 'M', 'b ' + tc, 'middle', 28)
    else: b += T(mx, my - 2, n, 'b', 'middle', 28) + T(mx, my + 24, d, '', 'middle', 20)
b += T(cxc, cyc + 8, 'Interphase', 'mu', 'middle', 24)
for a, lab, (lx, ly, an) in ((180, 'G1/S', (cxc, 496, 'middle')), (0, 'G2/M', (cxc - 14, 34, 'end')), (30, 'Spindle', (pt(30, ro + 26)[0] + 6, pt(30, ro + 26)[1] + 2, 'start'))):
    p0, p1 = pt(a, ri - 10), pt(a, ro + 12)
    b += line(p0, p1, c='ln', more='style="stroke-width:7"') + T(lx, ly, lab, 'b', an, 24)
# direction arrow on the outside
a0, a1, rr = 205, 255, ro + 24
q0, q1 = pt(a0, rr), pt(a1, rr)
b += P(f'M{q0[0]:.1f} {q0[1]:.1f} A{rr} {rr} 0 0 1 {q1[0]:.1f} {q1[1]:.1f}', 'th')
tx_, ty_ = -math.cos(math.radians(a1)), -math.sin(math.radians(a1))
b += P(f'M{q1[0] - 14 * tx_:.1f} {q1[1] - 14 * ty_:.1f} L{q1[0] + 8 * ty_:.1f} {q1[1] - 8 * tx_:.1f} L{q1[0] - 8 * ty_:.1f} {q1[1] + 8 * tx_:.1f} Z', 'fr')
# G0
g = (575, 400)
b += C(*g, 40, 'ft') + T(g[0], g[1] + 9, 'G0', 'b', 'middle', 28)
p = pt(125, ro + 4); b += arrow(p[0], p[1], g[0] - 30, g[1] - 36)
p = pt(145, ro + 4); b += arrow(g[0] - 44, g[1] - 4, p[0] + 8, p[1] + 4)
b += T(640, 60, 'Checkpoints', 'b', z=28)
b += lines(640, 104, ['{v:G1/S}: is the DNA intact?', 'Is the cell large enough?'], z=24)
b += lines(640, 194, ['{v:G2/M}: is all DNA copied', 'without errors?'], z=24)
b += lines(640, 284, ['{v:Spindle}: is each chromosome', 'attached to the spindle?'], z=24)
b += lines(640, 386, ['{v:G0}: the cell stops dividing.', 'A signal can bring it back.'], z=24)
save('cycle', 'The cell cycle: G1, S, G2 and mitosis, with three checkpoints and the G0 exit', W, 505, b)

# ---- mitosis: 2n = 4, one step for each phase
G = 7
def side(x, y, r, s, d): a = math.radians(r); return (x + d * G * s * math.cos(a), y + d * G * s * math.sin(a), r, s)
def chromo(L, ps, ana, telo):
    """ps: the chromosome for steps 0 to 3. ana and telo: the places of the left and right chromatid in steps 4 and 5."""
    l = [side(*p, -1) for p in ps] + [ana[0], telo[0]]
    r = [side(*p, 1) for p in ps] + [ana[1], telo[1]]
    return move(tid('var(--ink)', L, -1), l) + move(tid('var(--ink)', L, 1), r)
X0, Y0 = 330, 220
cells = move(C(0, 0, 190, 'cell'), [(X0, Y0, 0, 1)] * 5 + [(190, Y0, 0, .72)]) + move(C(0, 0, 190, 'cell'), [(X0, Y0, 0, 1)] * 5 + [(470, Y0, 0, .72)])
nuc = on(C(X0, Y0, 115, 'th dash'), 0, 1) + on(C(190, Y0, 78, 'th dash') + C(470, Y0, 78, 'th dash'), 5)
poles = on(C(150, Y0, 8, 'fi') + C(510, Y0, 8, 'fi'), 1, 4)
ys = (96, 198, 284, 354)
sp = ''.join(line((150, Y0), (X0 - 10, y), c='th') + line((510, Y0), (X0 + 10, y), c='th') for y in ys)
ya = (110, 196, 268, 326)
sp4 = ''.join(line((150, Y0), (230, y), c='th') + line((510, Y0), (430, y), c='th') for y in ya)
A = chromo(110, [(290, 175, 30, .8), (285, 165, 25, 1), (285, 130, 20, 1), (X0, 96, 0, .8)], ((230, 110, 0, .7), (430, 110, 0, .7)), ((154, 220, 0, .6), (434, 220, 0, .6)))
B = chromo(110, [(370, 255, -40, .8), (382, 262, -35, 1), (375, 300, -20, 1), (X0, 198, 0, .8)], ((230, 196, 0, .7), (430, 196, 0, .7)), ((202, 220, 0, .6), (482, 220, 0, .6)))
c = chromo(70, [(300, 270, 70, .8), (280, 272, 60, 1), (375, 140, -30, 1), (X0, 284, 0, .8)], ((230, 268, 0, .7), (430, 268, 0, .7)), ((178, 226, 0, .6), (458, 226, 0, .6)))
d = chromo(70, [(370, 170, -70, .8), (388, 160, -60, 1), (285, 300, 30, 1), (X0, 354, 0, .8)], ((230, 326, 0, .7), (430, 326, 0, .7)), ((226, 226, 0, .6), (506, 226, 0, .6)))
S = [('Interphase', 'After S phase, each chromosome has two sister chromatids.', 'In the cell', 4, 8),
     ('Prophase', 'The chromosomes condense. The spindle starts to form.', 'In the cell', 4, 8),
     ('Prometaphase', 'The nuclear envelope breaks down. Spindle fibers attach at the kinetochores.', 'In the cell', 4, 8),
     ('Metaphase', 'The chromosomes line up at the middle of the cell.', 'In the cell', 4, 8),
     ('Anaphase', 'Sister chromatids separate. Each one is now a chromosome.', 'In the cell', 8, 8),
     ('Telophase', 'Two nuclei form. Cytokinesis divides the cell.', 'In each new cell', 4, 4)]
tx = ''
for k, (n, t, w, c_, d_) in enumerate(S):
    last = k == len(S) - 1
    tx += on(T(700, 46, n, 'b v', z=44) + wrap(700, 94, t, 26) + T(700, 300, w, 'mu', z=20) + T(700, 350, str(c_), 'b', z=44) + T(736, 348, 'chromosomes') + T(700, 402, str(d_), 'b', z=44) + T(736, 400, 'DNA molecules') + R(k * 186.3, 446, 180, 14, 'fv'), k, 99 if last else k)
bar = ''.join(R(k * 186.3, 446, 180, 14, 'fr') for k in range(6)) + T(0, 490, 'Interphase', 'b', z=20) + T(186.3, 490, 'Mitosis', 'b', z=20)
save('mitosis', 'The phases of mitosis for a cell with 2n = 4', W, 500, cells + nuc + poles + on(sp, 2, 3) + on(sp4, 4, 4) + A + B + c + d + bar + tx, 5)

# ---- cytokinesis: furrow and plate
b = T(20, 36, 'Animal cell', 'b', z=28) + T(600, 36, 'Plant cell', 'b', z=28)
fig8 = 'M270 90 C 140 90 90 150 90 225 C 90 300 140 360 270 360 C 300 360 300 300 300 300 C 300 300 300 360 330 360 C 460 360 510 300 510 225 C 510 150 460 90 330 90 C 300 90 300 150 300 150 C 300 150 300 90 270 90 Z'
fig8 = 'M300 132 C 270 85 110 70 95 225 C 110 380 270 365 300 318 C 330 365 490 380 505 225 C 490 70 330 85 300 132 Z'
s = P(fig8, 'cell') + C(190, 225, 50, 'th dash') + C(410, 225, 50, 'th dash')
s += C(300, 132, 9, 'fv') + C(300, 318, 9, 'fv') + arrow(300, 72, 300, 116) + arrow(300, 378, 300, 334)
b += pop(s, 0) + pop(lines(300, 420, ['A ring of actin pinches the', 'membrane: the cleavage furrow'], '', 'middle', 24), .2)
s = R(620, 85, 460, 280, 'cell', 'style="stroke:var(--ink);stroke-width:8" rx="6"') + C(740, 225, 50, 'th dash') + C(960, 225, 50, 'th dash')
s += ''.join(pop(C(850, y, 9, 'fv'), .3 + .06 * k) for k, y in enumerate(range(115, 345, 23)))
s += R(845, 175, 10, 100, 'fv', 'rx="5"')
b += pop(s, 0) + pop(lines(850, 420, ['Vesicles from the Golgi join', 'to make the cell plate'], '', 'middle', 24), .2)
save('cytokinesis', 'An animal cell divides with a cleavage furrow, and a plant cell builds a cell plate', W, 470, b)

# ---- cyclin: example curves
x0, y0, x1, y1 = 110, 360, 1080, 70
def X(t): return x0 + t * (x1 - x0) / 2
def Y(v): return y0 - v * (y0 - y1)
def curve(f, c, n=240): return f'<polyline points="{" ".join(f"{X(i * 2 / n):.1f},{Y(f(i * 2 / n)):.1f}" for i in range(n + 1))}" class="{c} draw" pathLength="1" style="fill:none"/>'
def cyc(t):
    u = t % 1
    return .1 + .8 * u / .9 if u < .9 else .9 - .8 * (u - .9) / .1
def mpf(t):
    u = t % 1
    if u < .78: return .04
    if u < .9: return .04 + .86 * (u - .78) / .12
    if u < .97: return .9 - .86 * (u - .9) / .07
    return .04
b = ''
for k in range(2):
    for a, b2, n in ((0, .4, 'G1'), (.4, .7, 'S'), (.7, .9, 'G2'), (.9, 1, 'M')):
        b += T((X(k + a) + X(k + b2)) / 2, y0 + 32, n, 'b' if n == 'M' else '', 'middle', 20)
        if a: b += line((X(k + a), y0), (X(k + a), y0 + 10), c='th')
    b += R(X(k + .9), y1, X(k + 1) - X(k + .9), y0 - y1, 'ft')
b += line((x0, y1 - 10), (x0, y0), (x1 + 10, y0))
b += T(x0, 46, 'Relative level', '', 'middle', 20) + T((x0 + x1) / 2, 430, 'Time: two cell cycles', '', 'middle', 20)
b += line((x0, Y(.5)), (x1, Y(.5)), c='th dash', more='style="stroke-width:3;stroke:var(--mute)"')
b += curve(cyc, 'ln') + curve(mpf, 'lv')
b += T(X(.45), Y(.5) - 58, 'Cyclin', 'b') + T(X(1.02), Y(.5) - 12, 'Cdk: the same level', 'mu', z=20)
b += T(X(.25), Y(.04) - 14, 'MPF activity: cyclin + Cdk', 'b v', z=20) + T(X(.9), Y(.9) - 14, 'G2/M', 'b v', 'middle', 20)
b += T(x1, 470, 'Example curves', 'mu', 'end', 20)
save('cyclin', 'Cyclin rises and falls in each cycle, Cdk stays the same, and MPF activity peaks at the G2/M point', W, 480, b)

# ---- cancer: three rows
b = ''
R3 = [('Normal cell', ['DNA is damaged'], ['p53 stops the cycle', 'at G1/S'], ['Repair, or', 'apoptosis'], True),
      ('Oncogene', ['A proto-oncogene', 'mutates'], ['The growth signal', 'stays on'], ['Division without', 'control'], False),
      ('Lost tumor', ['The p53 gene', 'mutates'], ['No stop at', 'the checkpoint'], ['Damaged cells', 'divide'], False)]
for k, (lab, a, m, e, ok) in enumerate(R3):
    y = 30 + 140 * k
    s = T(20, y + 40, lab, 'b')
    if k == 2: s += T(20, y + 70, 'suppressor', 'b')
    s += box(230, y, 250, 84, a) + arrow(484, y + 42, 540, y + 42) + box(546, y, 250, 84, m) + arrow(800, y + 42, 856, y + 42)
    s += box(862, y, 236, 84, e, 'fv' if ok else 'fi', 'w b')
    b += pop(s, .35 * k)
save('cancer', 'Normally p53 stops a damaged cell; an oncogene or a lost tumor suppressor lets cells divide without control', W, 400, b)
