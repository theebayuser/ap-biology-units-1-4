import VersoSlides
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

# Oxygen pulls the electrons, {class "hl"}[so water is polar]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/polar.svg"
:::

# Hydrogen bonds hold {class "hl"}[water together]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/hbond.svg"
:::

# Evaporation at the leaf {class "hl"}[pulls the water column up]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/xylem.svg"
:::

# Dehydration builds a polymer. {class "hl"}[Hydrolysis breaks it]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/polymer.svg"
:::

# Four macromolecules, {class "hl"}[four kinds of building block]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/macro.svg"
:::

# The R group decides {class "hl"}[how an amino acid acts]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/rgroups.svg"
:::

# A protein folds {class "hl"}[in four levels]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/protein.svg"
:::

# Double bonds bend the tail, {class "hl"}[so the fat stays liquid]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/lipids.svg"
:::

# Nucleic acids keep information {class "hl"}[in the base sequence]

%%%
state := some "tab:Molecules"
%%%

:::svg "figures/nucleic.svg"
:::

# Practice: {class "hl"}[count the water molecules]

%%%
state := some "tab:Molecules"
%%%

:::box "ask"
Hydrolysis breaks a chain of 10 amino acids into single amino acids. How many water molecules does it use?
:::

```chain +steps
10 amino acids | 9 peptide bonds hold them together
Hydrolysis | Each bond uses one water molecule
> Answer | 9 water molecules
```

# Prokaryotes lack {class "hl"}[a nucleus and organelles]

%%%
state := some "tab:Cells"
%%%

:::svg "figures/prokeuk.svg"
:::

# Each organelle {class "hl"}[has one main job]

%%%
state := some "tab:Cells"
%%%

:::svg "figures/organelles-pic.svg"
:::

# Plant cells have {class "hl"}[a wall and chloroplasts]

%%%
state := some "tab:Cells"
%%%

:::svg "figures/plantanimal-pic.svg"
:::

# Bound ribosomes make proteins {class "hl"}[that leave the cell]

%%%
state := some "tab:Cells"
%%%

:::svg "figures/endomembrane-pic.svg"
:::

# Mitochondria and chloroplasts {class "hl"}[were once bacteria]

%%%
state := some "tab:Cells"
%%%

:::svg "figures/endosymbiosis.svg"
:::

# Small cells have {class "hl"}[more surface per volume]

%%%
state := some "tab:Cells"
%%%

:::svg "figures/savol.svg"
:::

# Practice: {class "hl"}[which cube exchanges faster?]

%%%
state := some "tab:Cells"
%%%

:::box "ask"
Cell A is a cube with 1 µm sides. Cell B is a cube with 3 µm sides. Which cell exchanges materials faster for its size?
:::

```chain +steps
Cell A | Surface 6 µm², volume 1 µm³, ratio 6
Cell B | Surface 54 µm², volume 27 µm³, ratio 2
> Answer | Cell A: its ratio is three times larger
```

# The membrane is {class "hl"}[a fluid mosaic]

%%%
state := some "tab:Membranes"
%%%

:::svg "figures/mosaic-pic.svg"
:::

# Small nonpolar molecules cross. {class "hl"}[Ions need a protein]

%%%
state := some "tab:Membranes"
%%%

:::svg "figures/permeable.svg"
:::

# Passive needs no energy, {class "hl"}[active uses ATP]

%%%
state := some "tab:Membranes"
%%%

:::svg "figures/transport.svg"
:::

# Vesicles move {class "hl"}[large molecules]

%%%
state := some "tab:Membranes"
%%%

:::svg "figures/bulk.svg"
:::

# Water moves {class "hl"}[toward more solute]

%%%
state := some "tab:Membranes"
%%%

:::svg "figures/tonicity.svg"
:::

# Water moves to {class "hl"}[the lower water potential]

%%%
state := some "tab:Membranes"
%%%

:::svg "figures/potential.svg"
:::

# Practice: {class "hl"}[find the water potential]

%%%
state := some "tab:Membranes"
%%%

:::box "ask"
Potato cores in 0.3 M sucrose at 22 °C do not gain or lose mass. What is the water potential of the potato cells?
:::

```chain +steps
Formula | $`\Psi_s = -iCRT`; i = 1, C = 0.3, T = 295 K
Result | $`\Psi_s = -7.4` bar; the open cup has $`\Psi_p = 0`
> Potato cells | $`\Psi = -7.4` bar, because no water moves
```

# Enzymes lower {class "hl"}[the activation energy]

%%%
state := some "tab:Enzymes"
%%%

:::svg "figures/activation.svg"
:::

# Shape and charge must match {class "hl"}[the active site]

%%%
state := some "tab:Enzymes"
%%%

:::svg "figures/activesite.svg"
:::

# Each enzyme has {class "hl"}[an optimum temperature and pH]

%%%
state := some "tab:Enzymes"
%%%

:::svg "figures/optimum.svg"
:::

# Inhibitors block the site {class "hl"}[or change its shape]

%%%
state := some "tab:Enzymes"
%%%

:::svg "figures/inhibit.svg"
:::

# The rate levels off {class "hl"}[when all enzymes are busy]

%%%
state := some "tab:Enzymes"
%%%

:::svg "figures/rate.svg"
:::

# ATP pays {class "hl"}[for the reactions that need energy]

%%%
state := some "tab:Enzymes"
%%%

:::svg "figures/coupling.svg"
:::

# Respiration takes glucose apart {class "hl"}[in four stages]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/resp.svg"
:::

# Pumped protons flow back {class "hl"}[through ATP synthase]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/etc.svg"
:::

# Without oxygen, {class "hl"}[fermentation recycles NAD⁺]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/ferment.svg"
:::

# Light reactions make {class "hl"}[ATP and NADPH]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/light.svg"
:::

# The Calvin cycle uses them {class "hl"}[to fix CO₂]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/calvin.svg"
:::

# Two chains, {class "hl"}[two final electron acceptors]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/mirror.svg"
:::

# Leaf disks float {class "hl"}[when they make oxygen]

%%%
state := some "tab:Energy"
%%%

:::svg "figures/leafdisk.svg"
:::

# Controls let you {class "hl"}[justify a claim]

%%%
state := some "tab:Energy"
%%%

```tabcards
− | Negative control | No result is expected; Disks in water with no bicarbonate do not float
+ | Positive control | A result is known; Disks in bicarbonate under strong light float
? | Test | One variable changes; Light color, light intensity or temperature
! | Claim | Say what the data show; Justify it with the data and the controls
```

# Organisms differ in {class "hl"}[acceptors and heat]

%%%
state := some "tab:Energy"
%%%

```tabcards
1 | Aerobes | Final acceptor: O₂; Respiration in mitochondria, or in the plasma membrane of aerobic prokaryotes
2 | Anaerobic prokaryotes | Final acceptor: another molecule; For example sulfate or nitrate, not O₂
3 | Endotherms | Higher metabolic rate; Heat from respiration keeps the body warm; Ectotherms have a lower rate
```

# Practice: {class "hl"}[protons leak, so heat is made]

%%%
state := some "tab:Energy"
%%%

:::box "ask"
A protein lets protons pass back through the inner mitochondrial membrane without ATP synthase. What happens?
:::

```chain +steps
Gradient | Protons leak, so the gradient becomes smaller
ATP | ATP synthase makes less ATP
> Energy | It leaves as heat, which keeps endotherms warm
```

# Cells signal by contact, {class "hl"}[near or far]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/distance.svg"
:::

# Reception, transduction, {class "hl"}[response]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/stages.svg"
:::

# Each kinase turns on many, {class "hl"}[so the signal grows]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/cascade.svg"
:::

# A second messenger {class "hl"}[carries the signal inside]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/camp.svg"
:::

# Block the inhibitor {class "hl"}[and the response occurs]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/doubleneg.svg"
:::

# Negative feedback returns, {class "hl"}[positive pushes on]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/feedback.svg"
:::

# Five systems {class "hl"}[use the same steps]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/examples.svg"
:::

# Bacteria count each other {class "hl"}[with signal molecules]

%%%
state := some "tab:Signals"
%%%

:::svg "figures/quorum.svg"
:::

# Checkpoints control {class "hl"}[each stage of the cycle]

%%%
state := some "tab:Cell_cycle"
%%%

:::svg "figures/cycle.svg"
:::

# Mitosis gives each cell {class "hl"}[a full copy of the genome]

%%%
state := some "tab:Cell_cycle"
%%%

:::svg "figures/mitosis.svg"
:::

# Mitosis is for growth, {class "hl"}[repair and asexual reproduction]

%%%
state := some "tab:Cell_cycle"
%%%

```tabcards
1 | Growth | More cells; A zygote becomes an organism
2 | Repair | New cells replace damaged ones; A cut in the skin closes
3 | Asexual reproduction | One parent, identical offspring; Yeast buds, and plants grow from cuttings
```

# Animal cells pinch. {class "hl"}[Plant cells build a plate]

%%%
state := some "tab:Cell_cycle"
%%%

:::svg "figures/cytokinesis.svg"
:::

# Cyclin rises and falls. {class "hl"}[Cdk stays the same]

%%%
state := some "tab:Cell_cycle"
%%%

:::svg "figures/cyclin.svg"
:::

# Lost control {class "hl"}[can cause cancer]

%%%
state := some "tab:Cell_cycle"
%%%

:::svg "figures/cancer.svg"
:::

# Practice: {class "hl"}[count through mitosis]

%%%
state := some "tab:Cell_cycle"
%%%

:::box "ask"
A human cell in G1 has 46 chromosomes. How many chromosomes and DNA molecules does it have in metaphase, and in each daughter cell?
:::

```chain +steps
Metaphase | 46 chromosomes; 92 DNA molecules
Anaphase | Sister chromatids separate: 92 chromosomes
> Each daughter cell | 46 chromosomes; 46 DNA molecules
```

# Shape, gradients, signals

%%%
state := some "end"
%%%

# Sources

:::box "refs"
* College Board, AP Biology Course and Exam Description, 2025: Units 1 to 4, and the formula sheet
* OpenStax, Biology for AP Courses: chapter 2 (water), chapter 3 (macromolecules), chapter 30.5 (transpiration)
* OpenStax, Biology for AP Courses: chapter 4 (cells, endosymbiosis), chapter 5 (membranes, tonicity, the sodium-potassium pump)
* OpenStax, Biology for AP Courses: chapter 6 (ATP, enzymes), chapter 7 (respiration), chapter 8 (photosynthesis)
* OpenStax, Biology for AP Courses: chapter 9 (cell communication, quorum sensing), chapter 10 (cell cycle, cancer)
* Pictures of the animal cell, the plant cell, the endomembrane system and the cell membrane: Mariana Ruiz (LadyofHats), Wikimedia Commons, public domain. The labels were removed and drawn again.
:::
