# Writes Slides.lean: one line for each slide, so that the order is easy to change.
# A slide whose figure is not drawn yet is left out, and its name is printed.
import pathlib, sys
H = '''import VersoSlides
import Deck
import Visuals
import Elements

open VersoSlides

set_option verso.code.warnLineLength 500

#doc (Slides) "Units 1 to 4: Molecules, Cells, Energy, Signals" =>

# Life runs on shape and gradients

%%%
state := some "cover"
%%%

::::box "object"
:::svg "figures/cover.svg"
:::
::::

:::box "who"
AP Biology, Units 1 to 4
:::
'''
missing = []
def s(tab, a, b, body): return f'\n# {a} {{class "hl"}}[{b}]\n\n%%%\nstate := some "tab:{tab}"\n%%%\n\n{body}\n'
def f(tab, a, b, n):
    if not pathlib.Path(f'figures/{n}.svg').exists(): missing.append(n); return ''
    return s(tab, a, b, f':::svg "figures/{n}.svg"\n:::')
def q(tab, a, b, ask, steps): return s(tab, a, b, f':::box "ask"\n{ask}\n:::\n\n```chain +steps\n{steps}\n```')
d = H
# ---- Unit 1: Molecules
T = 'Molecules'
d += f(T, 'Oxygen pulls the electrons,', 'so water is polar', 'polar')
d += f(T, 'Hydrogen bonds hold', 'water together', 'hbond')
d += f(T, 'Evaporation at the leaf', 'pulls the water column up', 'xylem')
d += f(T, 'Dehydration builds a polymer.', 'Hydrolysis breaks it', 'polymer')
d += f(T, 'Four macromolecules,', 'four kinds of building block', 'macro')
d += f(T, 'The R group decides', 'how an amino acid acts', 'rgroups')
d += f(T, 'A protein folds', 'in four levels', 'protein')
d += f(T, 'Double bonds bend the tail,', 'so the fat stays liquid', 'lipids')
d += f(T, 'Nucleic acids keep information', 'in the base sequence', 'nucleic')
d += q(T, 'Practice:', 'count the water molecules', 'Hydrolysis breaks a chain of 10 amino acids into single amino acids. How many water molecules does it use?', '10 amino acids | 9 peptide bonds hold them together\nHydrolysis | Each bond uses one water molecule\n> Answer | 9 water molecules')
# ---- Unit 2: Cells
T = 'Cells'
d += f(T, 'Prokaryotes lack', 'a nucleus and organelles', 'prokeuk')
d += f(T, 'Each organelle', 'has one main job', 'organelles-pic')
d += f(T, 'Plant cells have', 'a wall and chloroplasts', 'plantanimal-pic')
d += f(T, 'Bound ribosomes make proteins', 'that leave the cell', 'endomembrane-pic')
d += f(T, 'Mitochondria and chloroplasts', 'were once bacteria', 'endosymbiosis')
d += f(T, 'Small cells have', 'more surface per volume', 'savol')
d += q(T, 'Practice:', 'which cube exchanges faster?', 'Cell A is a cube with 1 µm sides. Cell B is a cube with 3 µm sides. Which cell exchanges materials faster for its size?', 'Cell A | Surface 6 µm², volume 1 µm³, ratio 6\nCell B | Surface 54 µm², volume 27 µm³, ratio 2\n> Answer | Cell A: its ratio is three times larger')
# ---- Unit 2: Membranes
T = 'Membranes'
d += f(T, 'The membrane is', 'a fluid mosaic', 'mosaic-pic')
d += f(T, 'Small nonpolar molecules cross.', 'Ions need a protein', 'permeable')
d += f(T, 'Passive needs no energy,', 'active uses ATP', 'transport')
d += f(T, 'Vesicles move', 'large molecules', 'bulk')
d += f(T, 'Water moves', 'toward more solute', 'tonicity')
d += f(T, 'Water moves to', 'the lower water potential', 'potential')
d += q(T, 'Practice:', 'find the water potential', 'Potato cores in 0.3 M sucrose at 22 °C do not gain or lose mass. What is the water potential of the potato cells?', 'Formula | $`\\Psi_s = -iCRT`; i = 1, C = 0.3, T = 295 K\nResult | $`\\Psi_s = -7.4` bar; the open cup has $`\\Psi_p = 0`\n> Potato cells | $`\\Psi = -7.4` bar, because no water moves')
# ---- Unit 3: Enzymes
T = 'Enzymes'
d += f(T, 'Enzymes lower', 'the activation energy', 'activation')
d += f(T, 'Shape and charge must match', 'the active site', 'activesite')
d += f(T, 'Each enzyme has', 'an optimum temperature and pH', 'optimum')
d += f(T, 'Inhibitors block the site', 'or change its shape', 'inhibit')
d += f(T, 'The rate levels off', 'when all enzymes are busy', 'rate')
d += f(T, 'ATP pays', 'for the reactions that need energy', 'coupling')
# ---- Unit 3: Energy
T = 'Energy'
d += f(T, 'Respiration takes glucose apart', 'in four stages', 'resp')
d += f(T, 'Pumped protons flow back', 'through ATP synthase', 'etc')
d += f(T, 'Without oxygen,', 'fermentation recycles NAD⁺', 'ferment')
d += f(T, 'Light reactions make', 'ATP and NADPH', 'light')
d += f(T, 'The Calvin cycle uses them', 'to fix CO₂', 'calvin')
d += f(T, 'Two chains,', 'two final electron acceptors', 'mirror')
d += f(T, 'Leaf disks float', 'when they make oxygen', 'leafdisk')
d += s(T, 'Controls let you', 'justify a claim', '''```tabcards
− | Negative control | No result is expected; Disks in water with no bicarbonate do not float
+ | Positive control | A result is known; Disks in bicarbonate under strong light float
? | Test | One variable changes; Light color, light intensity or temperature
! | Claim | Say what the data show; Justify it with the data and the controls
```''')
d += s(T, 'Organisms differ in', 'acceptors and heat', '''```tabcards
1 | Aerobes | Final acceptor: O₂; Respiration in mitochondria, or in the plasma membrane of aerobic prokaryotes
2 | Anaerobic prokaryotes | Final acceptor: another molecule; For example sulfate or nitrate, not O₂
3 | Endotherms | Higher metabolic rate; Heat from respiration keeps the body warm; Ectotherms have a lower rate
```''')
d += q(T, 'Practice:', 'protons leak, so heat is made', 'A protein lets protons pass back through the inner mitochondrial membrane without ATP synthase. What happens?', 'Gradient | Protons leak, so the gradient becomes smaller\nATP | ATP synthase makes less ATP\n> Energy | It leaves as heat, which keeps endotherms warm')
# ---- Unit 4: Signals
T = 'Signals'
d += f(T, 'Cells signal by contact,', 'near or far', 'distance')
d += f(T, 'Reception, transduction,', 'response', 'stages')
d += f(T, 'Each kinase turns on many,', 'so the signal grows', 'cascade')
d += f(T, 'A second messenger', 'carries the signal inside', 'camp')
d += f(T, 'Block the inhibitor', 'and the response occurs', 'doubleneg')
d += f(T, 'Negative feedback returns,', 'positive pushes on', 'feedback')
d += f(T, 'Five systems', 'use the same steps', 'examples')
d += f(T, 'Bacteria count each other', 'with signal molecules', 'quorum')
# ---- Unit 4: Cell cycle
T = 'Cell_cycle'
d += f(T, 'Checkpoints control', 'each stage of the cycle', 'cycle')
d += f(T, 'Mitosis gives each cell', 'a full copy of the genome', 'mitosis')
d += s(T, 'Mitosis is for growth,', 'repair and asexual reproduction', '''```tabcards
1 | Growth | More cells; A zygote becomes an organism
2 | Repair | New cells replace damaged ones; A cut in the skin closes
3 | Asexual reproduction | One parent, identical offspring; Yeast buds, and plants grow from cuttings
```''')
d += f(T, 'Animal cells pinch.', 'Plant cells build a plate', 'cytokinesis')
d += f(T, 'Cyclin rises and falls.', 'Cdk stays the same', 'cyclin')
d += f(T, 'Lost control', 'can cause cancer', 'cancer')
d += q(T, 'Practice:', 'count through mitosis', 'A human cell in G1 has 46 chromosomes. How many chromosomes and DNA molecules does it have in metaphase, and in each daughter cell?', 'Metaphase | 46 chromosomes; 92 DNA molecules\nAnaphase | Sister chromatids separate: 92 chromosomes\n> Each daughter cell | 46 chromosomes; 46 DNA molecules')
d += '''
# Shape, gradients, signals

%%%
state := some "end"
%%%

# Sources

:::box "refs"
* College Board, AP Biology Course and Exam Description, 2025: Units 1 to 4, and the formula sheet
SOURCES
:::
'''
extra = pathlib.Path('sources.txt').read_text().strip() if pathlib.Path('sources.txt').exists() else ''
d = d.replace('SOURCES\n', extra + '\n' if extra else '')
open('Slides.lean', 'w').write(d)
if missing: print('not drawn yet:', ' '.join(missing), file=sys.stderr)
