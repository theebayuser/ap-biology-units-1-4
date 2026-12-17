"""Slides that use a picture from Wikimedia Commons (pictures/, see pictures/README.md), with new labels in the deck font.
The positions of the parts come from the leader lines of the original labels."""
from fig import *
import re, pathlib
W = 1118

def pic(name, x, y, w, again=''):
    """The picture, `w` wide, with its top left corner at (x, y). Returns the svg and its height."""
    s = pathlib.Path(f'pictures/{name}.svg').read_text()
    vb = re.search(r'viewBox ([-\d. ]+) -->', s).group(1); _, _, vw, vh = map(float, vb.split())
    h = w * vh / vw
    if again:  # a second copy of a picture in the deck needs its own ids
        p = name[:2] + '-'; body = s.split('-->', 1)[1]
        s = s.split('-->', 1)[0] + '-->' + re.sub(rf'(id="|#|\.|class="){p}', rf'\g<1>{again}-', body)
    return f'<svg x="{x:g}" y="{y:g}" width="{w:g}" height="{h:.1f}" viewBox="{vb}" overflow="hidden">{s.split("-->", 1)[1]}</svg>', h

def at_pic(x0, y0, k): return lambda X, Y: (x0 + k * X, y0 + k * Y)

def lead(x1, y1, x2, y2):
    """A leader line from a label to a part, with a dot on the part."""
    return (f'<path d="M{x1:g} {y1:g} L{x2:.1f} {y2:.1f}" style="fill:none;stroke:var(--ground);stroke-width:4"/>'
            f'<path d="M{x1:g} {y1:g} L{x2:.1f} {y2:.1f}" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="4.5" style="fill:var(--ink);stroke:var(--ground);stroke-width:2"/>')

def label(x, y, name, job, a='start', c='b'):
    return T(x, y, name, c, a, 20) + (T(x, y + 24, job, 'mu', a, 20) if job else '')

# ---- organelles: an animal cell, each part with its job
P, h = pic('animal-cell', 300, 66, 520)
f = at_pic(300, 66, 520 / 560)
L = [('Plasma membrane', 'Lets in what the cell needs', (105, 65)), ('Golgi apparatus', 'Modifies and ships proteins', (170, 105)),
     ('Nucleus', 'Holds the DNA', (255, 112)), ('Ribosomes', 'Make proteins', (202, 122)),
     ('Rough ER', 'Folds proteins for export', (190, 150)), ('Smooth ER', 'Makes lipids', (230, 168))]
R_ = [('Peroxisome', 'Breaks down fatty acids', (336, 82)), ('Lysosome', 'Digests with enzymes', (405, 81)),
      ('Mitochondrion', 'Makes {e:ATP}', (409, 104)), ('Centrosome', 'Organizes microtubules', (332, 162)),
      ('Secretory vesicle', 'Carries proteins out', (378, 190))]
b = P
for k, (n, j, p) in enumerate(L):
    y = 52 + 76 * k
    b += pop(lead(282, y - 6, *f(*p)) + label(270, y, n, j, 'end'), .1 + .05 * k)
for k, (n, j, p) in enumerate(R_):
    y = 90 + 76 * k
    b += pop(lead(836, y - 6, *f(*p)) + label(848, y, n, j), .1 + .05 * k)
save('organelles-pic', 'An animal cell with its organelles and the job of each one. Picture: Mariana Ruiz (LadyofHats), public domain', W, 470, b)

# ---- plant cell and animal cell
b = ''
Pp, hp = pic('plant-cell', 20, 60, 440); fp = at_pic(20, 60, 440 / 470)
Pa, ha = pic('animal-cell', 650, 230 - 285 / 2 + 2, 440, 'an2'); fa = at_pic(650, 230 - 285 / 2 + 2, 440 / 560)
b += T(240, 30, 'Plant cell', 'b', 'middle', 24) + T(870, 30, 'Animal cell', 'b', 'middle', 24) + Pp + Pa
for k, (n, p) in enumerate((('Cell wall', (105, 170)), ('Chloroplast', (150, 125)), ('Central vacuole', (210, 140)))):
    x = 40 + 150 * k
    b += pop(lead(x + 40, 426, *fp(*p)) + T(x, 450, n, 'b v', z=20), .2 + .1 * k)
for k, (n, p) in enumerate((('Centrosome', (332, 162)), ('Lysosome', (405, 81)))):
    x = 700 + 190 * k
    b += pop(lead(x + 40, 426, *fa(*p)) + T(x, 450, n, 'b v', z=20), .5 + .1 * k)
b += R(20, 470, 16, 16, 'fv') + T(44, 484, 'Only in this kind of cell', z=20) + T(1098, 484, 'Both: nucleus, mitochondria, ER, Golgi', 'mu', 'end', 20)
save('plantanimal-pic', 'A plant cell and an animal cell. The parts that only one of them has are named. Pictures: Mariana Ruiz (LadyofHats), public domain', W, 490, b)

# ---- endomembrane: the path of a protein that leaves the cell, one step on each click
P, h = pic('endomembrane', 0, 10, 540); f = at_pic(0, 10, 540 / 560)
b = P
# This row order is the one with no crossed lines.
rows = [('1', 'Rough ER', 'Ribosomes on it make the protein', (300, 150), 0),
        (None, 'Nucleus', 'Sends the mRNA to the ribosomes', (500, 135), 0),
        ('2', 'Golgi apparatus', 'Modifies and sorts the protein', (115, 205), 1),
        (None, 'Smooth ER', 'Makes lipids', (230, 250), 0),
        ('3', 'Secretory vesicle', 'Carries it to the membrane', (225, 285), 2),
        (None, 'Lysosome', 'Also made by the Golgi', (202, 340), 0),
        ('4', 'Plasma membrane', 'The vesicle fuses: exocytosis', (400, 450), 3)]
for k, (num, n, j, p, step) in enumerate(rows):
    y = 36 + 62 * k
    x = 640
    s = lead(628, y - 6, *f(*p)) + (T(x, y, num, 'b v', z=20) if num else '') + label(x + 28, y, n, j, c='b v' if num else 'b')
    b += on(s, step) if step else s
b += on(T(668, 470, '{v:Free ribosomes} make proteins', z=20) + T(668, 494, 'that stay in the cytosol.', z=20), 3)
save('endomembrane-pic', 'The endomembrane system and the path of a protein that leaves the cell. Picture: Mariana Ruiz (LadyofHats), public domain', W, 500, b, 3)

# ---- fluid mosaic
P, h = pic('membrane', 109, 80, 900); f = at_pic(109, 80, 1)
b = P + T(1110, 100, 'Outside the cell', 'mu', 'end', 20) + T(1110, 430, 'Cytoplasm', 'mu', 'end', 20)
top = [('Channel protein', 'Passage for ions', (60, 135), 110), ('Glycolipid', 'Recognition', (185, 110), 330), ('Glycoprotein', 'Recognition', (335, 70), 540)]
bot = [('Cholesterol', 'Keeps fluidity steady', (135, 165), 110), ('Peripheral protein', 'Support, enzymes', (265, 210), 330),
       ('Integral protein', 'Transport, receptors', (450, 145), 550), ('Cytoskeleton', 'Holds the shape', (595, 278), 770),
       ('Phospholipid', 'Polar head, nonpolar tails', (858, 245), 990)]
for k, (n, j, p, x) in enumerate(top):
    b += pop(lead(x, 58, *f(*p)) + label(x, 18, n, j, 'middle'), .1 * k)
for k, (n, j, p, x) in enumerate(bot):
    b += pop(lead(x, 458, *f(*p)) + label(x, 478, n, j, 'middle'), .3 + .1 * k)
save('mosaic-pic', 'The fluid mosaic model of the cell membrane. Picture: Mariana Ruiz (LadyofHats), public domain', W, 510, b)
