# AP Biology Units 1 to 4: Molecules, Cells, Energy, Signals

**Slides:** https://theebayuser.github.io/ap-biology-units-1-4/ · [PDF](units1-4.pdf)

Built with [Verso](https://github.com/leanprover/verso-slides). `mk.py` writes the text in `Slides.lean`. `figs_0.py`, `figs_a.py`, `figs_b.py`, `figs_c.py` and `figs_d.py` draw the figures. The design is in `theme.css`.

To build: `for f in figs_0 figs_a figs_b figs_c figs_d; do python3 $f.py; done && python3 mk.py && lake run versoMain Main.lean`. To look at one figure: `uv run --no-project peek.py NAME`.

All figures are new drawings. Curves and counts marked "Example" are not measured data. The sources of the facts are on the last slide. AP is a trademark of the College Board, which has no connection with this project.
