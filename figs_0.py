"""Cover, and the first figure of Molecules. Blue is water, orange is energy, green is the result."""
from fig import *
import math
W = 1118

# ---- cover: water molecules pass a channel in a membrane
def lipid(x, y, up):
    d = -1 if up else 1
    s = C(x, y, 13, 'fen' if False else 'fi')
    s += P(f'M{x - 5} {y + d * 12} q -6 {d * 30} 0 {d * 62}', 'ln') + P(f'M{x + 5} {y + d * 12} q 6 {d * 30} 0 {d * 62}', 'ln')
    return s
b = ''
for x in list(range(30, 150, 30)) + list(range(270, 400, 30)):
    b += lipid(x, 150, True) + lipid(x, 290, False)
b += R(160, 118, 30, 204, 'fv', 'rx="10"') + R(230, 118, 30, 204, 'fv', 'rx="10"')
for k, y in enumerate((60, 220, 380)):
    b += f'<g class="flow" style="--d:{k * .5:.1f}s">{water(210, y, .55)}</g>'
save('cover', 'Water molecules pass through a channel protein in a membrane', 420, 440, b)

# ---- water is polar
b = ''
b += pop(at(300, 270, '<ellipse cx="0" cy="-10" rx="150" ry="120" class="ft"/>'), 0)
b += pop(water(300, 230, 2.2), .15)
b += pop(T(300, 140, '{m:δ}−', 'b', 'middle', 44) + T(150, 380, '{m:δ}+', 'b', 'middle', 44) + T(450, 380, '{m:δ}+', 'b', 'middle', 44), .4)
b += pop(T(300, 240, 'O', 'w b', 'middle', 28) + T(220, 302, 'H', 'b', 'middle', 28) + T(380, 302, 'H', 'b', 'middle', 28), .15)
b += lines(640, 150, ['Oxygen pulls the shared', 'electrons toward itself.'], z=28)
b += lines(640, 260, ['So the oxygen side is', 'a little negative, and the', 'hydrogen sides are a little', 'positive.'], z=28)
b += T(640, 430, 'Bond angle: 104.5°', 'mu', z=24)
save('polar', 'A water molecule with a negative oxygen side and positive hydrogen sides', W, 470, b)
