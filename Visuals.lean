module

public import VersoSlides
public meta import VersoSlides
public meta import Verso.Doc.Elab

open Lean Verso Doc Elab ArgParse

/-! The visual elements: `flowchart`, `causes`, `tree`, `timeline`, `sankey`, `map`. Each one is a code block that holds
only the content. The sizes, gaps, arrows and colors come from here and from `visuals.css`.
Text is HTML, so that it wraps in its box. Lines and shapes are one SVG behind the text, in slide pixels. -/

public meta structure VizArgs where
  width : Nat := 1118
  unit : String := ""

section
variable [Monad m] [MonadError m] [MonadLiftT CoreM m]
public meta instance : FromArgs VizArgs m where
  fromArgs := (fun w u => { width := w.getD 1118, unit := u.getD "" }) <$> .named `width .nat true <*> .named `unit .string true
end

namespace Viz

meta def esc (s : String) : String :=
  (((s.replace "&" "&amp;").replace "<" "&lt;").replace ">" "&gt;").replace "\"" "&quot;"
meta def trim (s : String) : String := s.trimAscii.copy
meta def lines (s : String) : List String := (s.splitOn "\n").filter (!·.trimAscii.isEmpty)
meta def fl (n : Nat) : Float := n.toFloat
meta def maxF (l : List Float) : Float := l.foldl max 0

/-- The number of lines of text of `size` pixels in a box of width `w`. The estimate is a little high, so that text fits. -/
meta def lineCount (s : String) (w : Float) (size : Float := 20) : Nat := Id.run do
  let max := (w / (size * 0.55)).floor.toUInt64.toNat
  let mut (n, used) := (1, 0)
  for word in s.splitOn " " do
    let l := word.length
    if used > 0 && used + 1 + l > max then n := n + 1; used := l else used := used + l + (if used > 0 then 1 else 0)
  return n

meta structure Out where
  shapes : String := ""
  text : String := ""

meta def Out.shape (o : Out) (s : String) : Out := { o with shapes := o.shapes ++ s }
/-- A text box at a fixed place. The classes choose the color and the alignment. -/
meta def Out.box (o : Out) (cls : String) (x y w h : Float) (html : String) : Out :=
  { o with text := o.text ++ s!"<div class=\"{cls}\" style=\"left:{x}px;top:{y}px;width:{w}px;height:{h}px\"><span>{html}</span></div>" }
/-- A line through the points, with an arrowhead at the last point. -/
meta def Out.arrow (o : Out) (pts : List (Float × Float)) (head := true) : Out := Id.run do
  let some (x, y) := pts.getLast? | return o
  let (px, py) := pts.dropLast.getLastD (x, y)
  let (dx, dy) := (if x > px + 1 then (1.0, 0.0) else if x < px - 1 then (-1.0, 0.0) else if y > py then (0.0, 1.0) else (0.0, -1.0))
  let stop := if head then (x - dx * 10, y - dy * 10) else (x, y)
  let d := " L".intercalate ((pts.dropLast ++ [stop]).map fun (a, b) => s!"{a} {b}")
  let tip := if head then s!"<path class=\"head\" d=\"M{x} {y}L{x - dx * 14 - dy * 8} {y - dy * 14 - dx * 8}L{x - dx * 14 + dy * 8} {y - dy * 14 + dx * 8}Z\"/>" else ""
  return o.shape s!"<path class=\"line\" d=\"M{d}\"/>{tip}"

meta def Out.done (o : Out) (kind name : String) (w h : Float) : DocElabM Term := do
  let html := Lean.Html.raw s!"<div class=\"viz viz-{kind}\" data-drawn=\"{esc name}\" style=\"width:{w}px;height:{h}px\"><svg width=\"{w}\" height=\"{h}\" viewBox=\"0 0 {w} {h}\" aria-hidden=\"true\">{o.shapes}</svg>{o.text}</div>"
  ``(Verso.Doc.Block.other (VersoSlides.BlockExt.ofHtml $(quote html)) #[])

/-- A name and a rest, split at the first " : ". -/
meta def label (s : String) : String × String := match s.splitOn " : " with
  | a :: b :: r => (trim a, trim (" : ".intercalate (b :: r)))
  | _ => (trim s, "")

meta structure Graph where
  nodes : Array String := #[]
  edges : Array (Nat × Nat × String) := #[]

meta def Graph.node (g : Graph) (s : String) : Graph × Nat := match g.nodes.findIdx? (· == s) with
  | some i => (g, i)
  | none => ({ g with nodes := g.nodes.push s }, g.nodes.size)

/-- Reads lines `A -> B : label`. A line can be a chain `A -> B -> C`; the label belongs to the last arrow. -/
meta def graph (str : VersoCodeBlock) : DocElabM Graph := do
  let mut g : Graph := {}
  for l in lines str.getVersoCodeBlock do
    let (path, lab) := label l
    let names := (path.splitOn "->").map trim
    if names.length < 2 then throwErrorAt str "'{trim l}' has no arrow. Write 'A -> B'."
    if names.any (·.isEmpty) then throwErrorAt str "'{trim l}' has an arrow without a name at one side."
    let mut prev : Option Nat := none
    for (n, i) in names.zipIdx do
      let (g', k) := g.node n
      g := g'
      if let some p := prev then
        if p == k then throwErrorAt str "'{n}' points to itself."
        g := { g with edges := g.edges.push (p, k, if i + 1 == names.length then lab else "") }
      prev := some k
  if g.edges.isEmpty then throwErrorAt str "expected lines 'A -> B'."
  return g

/-- The column of each node: one more than the last node before it. `none` when the arrows make a loop. -/
meta def Graph.levels (g : Graph) : Option (Array Nat) := Id.run do
  let mut lv := g.nodes.map fun _ => 0
  for _ in [0:g.nodes.size + 1] do
    let mut moved := false
    for (a, b, _) in g.edges do
      if lv[b]! < lv[a]! + 1 then lv := lv.set! b (lv[a]! + 1); moved := true
    if !moved then return some lv
  return none

/-- Puts items near the places that they want, with a minimum distance, in the order of these places. -/
meta def spread (want : Array (Nat × Float × Float)) : Array (Nat × Float) := Id.run do
  -- (item, wanted center, size with the gap)
  let s := want.insertionSort fun a b => a.2.1 < b.2.1
  let mut out : Array (Nat × Float) := #[]
  let mut last : Option (Float × Float) := none
  for (i, c, h) in s do
    let y := match last with | some (y0, h0) => max c (y0 + (h0 + h) / 2) | none => c
    out := out.push (i, y); last := some (y, h)
  let shift := (s.foldl (· + ·.2.1) 0 - out.foldl (· + ·.2) 0) / fl s.size
  return out.map fun (i, y) => (i, y + shift)

end Viz
open Viz

/-- `flowchart`: lines `A -> B` or `A -> B : label`, from left to right. A name that ends in `?` is a decision. -/
@[code_block]
public meta def flowchart : CodeBlockExpanderOf VizArgs
  | args, str => do
    let g ← graph str
    let some lv := g.levels | throwErrorAt str "These arrows make a loop. Use the block 'causes' for a loop."
    let cols := lv.foldl max 0 + 1
    let w := fl args.width
    -- An arrow that jumps over a column gets an empty place in each column that it crosses.
    let n0 := g.nodes.size
    let mut level := lv
    let mut links : Array (Nat × Nat × String × Bool) := #[]
    for (a, b, l) in g.edges do
      let mut p := a
      let mut l := l
      for k in [lv[a]! + 1 : lv[b]!] do
        links := links.push (p, level.size, l, false); l := ""; p := level.size; level := level.push k
      links := links.push (p, b, l, true)
    -- The label stands in the gap after the box that its arrow leaves.
    let labelW (k : Nat) := maxF (g.edges.toList.map fun (a, _, l) => if l.isEmpty || lv[a]! != k then 0 else fl l.length * 11.5 + 66)
    let least := (List.range (cols - 1)).map fun k => max 52 (labelW k)
    let bw := min 300 ((w - least.foldl (· + ·) 0) / fl cols)
    if bw < 120 then throwErrorAt str "{cols} columns do not fit in {args.width} pixels. Make two slides, or make the labels shorter."
    let extra := if cols > 1 then min 110 ((w - fl cols * bw - least.foldl (· + ·) 0) / fl (cols - 1)) else 0
    let gapAt (k : Nat) := least[k]?.getD 0 + extra
    let x (k : Nat) := (List.range k).foldl (fun s i => s + bw + gapAt i) 0
    let size : Float := if cols ≤ 3 then 24 else 20
    let bh := max 84 (fl (g.nodes.foldl (fun m s => max m (lineCount s (bw - 32) size)) 1) * size * 1.25 + 32)
    let pitch := bh + 32
    let mut y := level.map fun _ => 0.0
    for k in [0:cols] do
      let mut want := #[]
      for i in [0:level.size] do if level[i]! == k then
        let parents := links.filter (·.2.1 == i)
        let c := if parents.isEmpty then fl want.size * pitch else
          parents.foldl (fun s (p, _) =>
            let sons := links.filter (·.1 == p)
            let pos := (sons.findIdx? (·.2.1 == i)).getD 0
            s + y[p]! + (fl pos - fl (sons.size - 1) / 2) * pitch) 0 / fl parents.size
        want := want.push (i, c, pitch)
      for (i, c) in spread want do y := y.set! i c
    let top := y.foldl min (y[0]!) - bh / 2
    let h := y.foldl max (y[0]!) + bh / 2 - top
    if h > 530 then throwErrorAt str "This flowchart is {h.round.toUInt64} pixels high, and a slide has 530. Make two slides."
    y := y.map (· - top)
    for (a, b, _) in links do
      for (c, d, _) in links do
        if level[a]! == level[c]! && y[a]! < y[c]! && y[b]! > y[d]! + 1 then
          throwErrorAt str "Two arrows cross after '{g.nodes[a]?.getD "a long arrow"}' and '{g.nodes[c]?.getD "a long arrow"}'. Change the order of the lines (the first line of a box is at the top), or make the chart simpler."
    let mut o : Out := {}
    for (a, b, l, last) in links do
      let x1 := if a < n0 then x level[a]! + bw else x level[a]! + bw / 2
      let x2 := if last then x level[b]! else x level[b]! + bw / 2
      let (ya, yb) := (y[a]!, y[b]!)
      let right := x level[a]! + bw
      -- Two separate pairs that cross the same gap must not share one vertical line.
      let lo := min ya yb; let hi := max ya yb
      let before := (links.filter fun (p, q, _, _) => p != a && q != b && level[p]! == level[a]! && y[p]! < ya &&
        (y[p]! - y[q]!).abs > 1 && min y[p]! y[q]! < hi && max y[p]! y[q]! > lo).size
      let gap := gapAt level[a]!
      let bend := (if labelW level[a]! > 0 then right + 20 else right + gap / 2) + fl before * 12
      o := o.arrow (if (ya - yb).abs < 1 then [(x1, ya), (x2, yb)] else [(x1, ya), (bend, ya), (bend, yb), (x2, yb)]) (head := last)
      unless l.isEmpty do o := o.box "label" (right + 30) (yb - 30) (gap - 46) 26 (esc l)
    for (s, i) in g.nodes.zipIdx do
      let final := !g.edges.any (·.1 == i)
      let cls := if s.endsWith "?" then "brand" else if final then "ink" else "tint"
      o := o.box s!"b {cls}{if size > 20 then " big" else ""}" (x lv[i]!) (y[i]! - bh / 2) bw bh (esc s)
    o.done "flowchart" s!"Flowchart: {g.nodes[0]!}" w h

/-- `causes`: lines `cause -> effect : label`. A chain becomes a row, a closed chain becomes a loop, and several causes of
one effect (or several effects of one cause) become a stack with one arrow. -/
@[code_block]
public meta def causes : CodeBlockExpanderOf VizArgs
  | args, str => do
    let g ← graph str
    let w := fl args.width
    let n := g.nodes.size
    let outs (i : Nat) := g.edges.filter (·.1 == i)
    let ins (i : Nat) := g.edges.filter (·.2.1 == i)
    let ids := List.range n
    let simple := ids.all fun i => (outs i).size ≤ 1 && (ins i).size ≤ 1
    let start := ids.find? fun i => (ins i).isEmpty
    let height (names : List String) (bw least : Float) := max least (fl (names.foldl (fun m s => max m (lineCount s (bw - 32) 24)) 1) * 30 + 44)
    let all := g.nodes.toList
    let mut o : Out := {}
    if simple && g.edges.size == (if start.isSome then n - 1 else n) then
      let mut order := #[start.getD 0]
      let mut labs : Array String := #[]
      for _ in [0:g.edges.size] do
        if let some (_, b, l) := (outs order.back!)[0]? then labs := labs.push l; order := order.push b
      unless start.isSome do order := order.pop
      if order.size != n then throwErrorAt str "These arrows make two separate diagrams. Use two blocks."
      let wide := maxF (labs.toList.map fun l => if l.isEmpty then 0 else fl l.length * 11.5 + 30)
      let gap := max 72 wide
      if start.isSome then
        let bw := min 360 ((w - fl (n - 1) * gap) / fl n)
        if bw < 130 then throwErrorAt str "{n} boxes do not fit in one row. Make two slides."
        let gap := min 170 ((w - fl n * bw) / fl (n - 1))
        let bh := height all bw 160
        for (i, k) in order.zipIdx do
          let x := fl k * (bw + gap)
          o := o.box (if k + 1 == n then "b big ink" else "b big tint") x 0 bw bh (esc g.nodes[i]!)
          if k + 1 < n then
            o := o.arrow [(x + bw + 6, bh / 2), (x + bw + gap - 6, bh / 2)]
            unless labs[k]!.isEmpty do o := o.box "label mid" (x + bw) (bh / 2 - 34) gap 26 (esc labs[k]!)
        o.done "causes" s!"Cause and effect: {g.nodes[order[0]!]!}" w bh
      else
        if n < 3 then throwErrorAt str "A loop needs three or more boxes."
        let m := (n + 1) / 2
        let bw := min 400 ((w - fl (m - 1) * gap) / fl m)
        if bw < 130 then throwErrorAt str "{n} boxes do not fit in one loop. Make it shorter."
        let gap := min 340 ((w - fl m * bw) / fl (m - 1))
        let used := fl m * bw + fl (m - 1) * gap
        let bh := height all bw 150
        let drop : Float := 120
        let left := (used - fl (n - m) * bw - fl (n - m - 1) * gap) / 2
        let at_ (k : Nat) : Float × Float := if k < m then (fl k * (bw + gap), 0) else (used - left - bw - fl (k - m) * (bw + gap), bh + drop)
        for (i, k) in order.zipIdx do
          let (x, y) := at_ k; let (x', y') := at_ ((k + 1) % n); let l := labs[k]!
          o := o.box "b big tint" x y bw bh (esc g.nodes[i]!)
          let c := y + bh / 2
          if y == y' then
            let (p, q) := if x' > x then (x + bw + 6, x' - 6) else (x - 6, x' + bw + 6)
            o := o.arrow [(p, c), (q, c)]
            unless l.isEmpty do o := o.box "label mid" (min p q) (c - 34) (p - q).abs 26 (esc l)
          else
            let (cx, cx') := (x + bw / 2, x' + bw / 2)
            let (p, q) := if y' > y then (y + bh + 6, y' - 6) else (y - 6, y' + bh + 6)
            if (cx - cx').abs < 1 then
              o := o.arrow [(cx, p), (cx', q)]
              unless l.isEmpty do o := o.box "label" (cx + 14) (bh + drop / 2 - 13) (bw / 2) 26 (esc l)
            else if y' > y then
              o := o.arrow [(cx, p), (cx, y' + bh / 2), (x' + bw + 6, y' + bh / 2)]
              unless l.isEmpty do o := o.box "label" (cx + 14) (bh + drop / 2 - 13) (bw / 2) 26 (esc l)
            else
              o := o.arrow [(x - 6, c), (cx', c), (cx', q)]
              unless l.isEmpty do o := o.box "label" (cx' + 14) (bh + drop / 2 - 13) (bw / 2) 26 (esc l)
        o.done "causes" s!"Loop: {g.nodes[order[0]!]!}" used (bh * 2 + drop)
    else
      -- Several causes of one effect, or the reverse.
      let last := ids.filter fun i => (outs i).isEmpty
      let first := ids.filter fun i => (ins i).isEmpty
      let many := if last.length == 1 then first else last
      let one := if last.length == 1 then last else first
      unless one.length == 1 && many.length + 1 == n && g.edges.size == many.length do
        throwErrorAt str "The block 'causes' draws a chain, a loop, or several causes of one effect. Use 'flowchart' for this diagram."
      let join := last.length == 1
      let gap : Float := 150
      let bw : Float := min 620 ((w - gap) * 0.6)
      let ow := w - gap - bw
      let bh : Float := max (min 110 ((380 + 20) / fl many.length - 20)) (fl ((many.map fun i => lineCount g.nodes[i]! (bw - 32) 24).foldl max 1) * 30 + 28)
      let pitch := bh + 20
      let h := fl many.length * pitch - 20
      if h > 530 then throwErrorAt str "{many.length} boxes do not fit in one column. Make two slides."
      let (mx, ox) := if join then (0.0, bw + gap) else (ow + gap, 0.0)
      let rail := if join then bw + 46 else ow + gap - 46
      for (i, k) in many.zipIdx do
        let y := fl k * pitch
        o := o.box (if join then "b big tint left" else "b big ink left") mx y bw bh (esc g.nodes[i]!)
        o := if join then o.arrow [(bw + 6, y + bh / 2), (rail, y + bh / 2)] (head := false) else o.arrow [(rail, y + bh / 2), (ow + gap - 6, y + bh / 2)]
      o := o.arrow [(rail, bh / 2 - 2), (rail, h - bh / 2 + 2)] (head := false)
      o := if join then o.arrow [(rail, h / 2), (bw + gap - 6, h / 2)] else o.arrow [(ow + 6, h / 2), (rail, h / 2)] (head := false)
      o := o.box (if join then "b big ink" else "b big tint") ox 0 ow h (esc g.nodes[one.head!]!)
      o.done "causes" s!"Cause and effect: {g.nodes[one.head!]!}" w h

/-- `tree`: one name in each line. Two spaces at the start put it one level lower. With more than six names in the lowest
level, that level becomes lists below their parents. -/
@[code_block]
public meta def tree : CodeBlockExpanderOf VizArgs
  | args, str => do
    let w := fl args.width
    let mut items : Array (String × Nat × Option Nat) := #[]
    for l in lines str.getVersoCodeBlock do
      let sp := (l.takeWhile (· == ' ')).copy.length
      if sp % 2 == 1 then throwErrorAt str "'{trim l}' starts with {sp} spaces. Use two spaces for each level."
      let d := sp / 2
      let parent := (List.range items.size).reverse.find? fun i => items[i]!.2.1 < d
      if items.isEmpty != (d == 0) then throwErrorAt str "A tree needs one name at the top, and '{trim l}' is not below it."
      if let some p := parent then if items[p]!.2.1 + 1 != d then throwErrorAt str "'{trim l}' is more than one level below '{items[p]!.1}'."
      items := items.push (trim l, d, parent)
    if items.size < 2 then throwErrorAt str "A tree needs two or more names."
    let depth := items.foldl (fun m i => max m i.2.1) 0
    let kids (i : Nat) := (List.range items.size).filter fun j => items[j]!.2.2 == some i
    let leaves := (List.range items.size).filter fun i => (kids i).isEmpty
    let stack := leaves.length > 6
    if stack && depth < 2 then throwErrorAt str "{leaves.length} names do not fit in one row. Put them in groups."
    let wide := if stack then (List.range items.size).filter fun i => items[i]!.2.1 + 1 == depth || ((kids i).isEmpty && items[i]!.2.1 < depth) else leaves
    if wide.length > 6 then throwErrorAt str "{wide.length} names do not fit in one row. Six is the limit."
    let gap := 20.0
    let bw := min (if stack then 540 else 300) ((w - fl (wide.length - 1) * gap) / fl wide.length)
    let size : Float := if bw > 230 then 24 else 20
    let pitch := if wide.length > 1 then (w - bw) / fl (wide.length - 1) else 0
    let rows := items.filter fun i => !stack || i.2.1 < depth
    let bh := max (if stack then 64 else 88) (fl (rows.foldl (fun m i => max m (lineCount i.1 (bw - 28) size)) 1) * size * 1.25 + 28)
    let vgap := if stack then 48.0 else 60.0
    let y (d : Nat) := fl d * (bh + vgap)
    let mut c := items.map fun _ => 0.0
    for (i, k) in wide.zipIdx do c := c.set! i (bw / 2 + fl k * pitch)
    for i in (List.range items.size).reverse do
      let ks := kids i
      unless ks.isEmpty || wide.contains i do c := c.set! i ((c[ks.head!]! + c[ks.getLast!]!) / 2)
    let mut o : Out := {}
    let mut h := y depth + bh
    if stack then h := 0
    for i in [0:items.size] do
      let (s, d, _) := items[i]!
      unless stack && d == depth do
        o := o.box s!"b {if d == 0 then "ink" else if d == 1 then "brand" else "tint"}{if size > 20 then " big" else ""}" (c[i]! - bw / 2) (y d) bw bh (esc s)
        h := max h (y d + bh)
        let ks := kids i
        if stack && d + 1 == depth then
          let t := y d + bh
          let kh := ks.foldl (fun m k => m + fl (lineCount items[k]!.1 (bw - 48)) * 25 + 16) 0
          let html := String.join (ks.map fun k => s!"<p>{esc items[k]!.1}</p>")
          o := { o with text := o.text ++ s!"<div class=\"items\" style=\"left:{c[i]! - bw / 2 + 14}px;top:{t}px;width:{bw - 14}px\">{html}</div>" }
          h := max h (t + kh)
        else unless ks.isEmpty do
          let m := y d + bh + vgap / 2
          o := o.arrow [(c[i]!, y d + bh), (c[i]!, m)] (head := false)
          for k in ks do
            o := o.arrow (if (c[k]! - c[i]!).abs < 1 then [(c[i]!, m), (c[k]!, y (d + 1))] else [(c[i]!, m), (c[k]!, m), (c[k]!, y (d + 1))]) (head := false)
    if h > 530 then throwErrorAt str "This tree is {h.round.toUInt64} pixels high, and a slide has 530. Make two slides."
    o.done "tree" s!"Tree: {items[0]!.1}" w h

/-- `timeline`: lines `date | title | text`. The text can be absent. `*` before a date marks the present: the part before it
is full, the part after it is open. -/
@[code_block]
public meta def timeline : CodeBlockExpanderOf VizArgs
  | args, str => do
    let w := fl args.width
    let rows ← (lines str.getVersoCodeBlock).mapM fun l => match (l.splitOn "|").map trim with
      | [a, b] => pure (a, b, "")
      | [a, b, c] => pure (a, b, c)
      | _ => throwErrorAt str "'{trim l}' does not have the form 'date | title | text'."
    let n := rows.length
    if n < 2 || n > 6 then throwErrorAt str "A timeline has 2 to 6 dates, and this one has {n}."
    let now := rows.findIdx? (·.1.startsWith "*")
    let gap := 24.0
    let cw := (w - fl (n - 1) * gap) / fl n
    let titleH := fl ((rows.map fun r => lineCount r.2.1 cw 24).foldl max 1) * 30
    let textH := fl ((rows.map fun r => if r.2.2.isEmpty then 0 else lineCount r.2.2 cw).foldl max 0) * 26
    let mut o : Out := {}
    let line : Float := 54
    for (r, k) in rows.zipIdx do
      let x := fl k * (cw + gap)
      let past := now.any (k ≤ ·)
      if k + 1 < n then o := o.shape s!"<path class=\"rail {if now.any (k < ·) then "full" else ""}\" d=\"M{x + 24} {line}H{x + cw + gap}\"/>"
      o := o.shape s!"<circle class=\"dot {if past then "full" else ""} {if now == some k then "now" else ""}\" cx=\"{x + 12}\" cy=\"{line}\" r=\"10\"/>"
      o := o.box "date" x 0 cw 34 (esc (trim (if r.1.startsWith "*" then (r.1.drop 1).copy else r.1)))
    let row (cls : String) (f : String × String × String → String) := String.join (rows.map fun r => s!"<p class=\"{cls}\">{esc (f r)}</p>")
    o := { o with text := o.text ++ s!"<div class=\"events\" style=\"top:{line + 24}px;width:{w}px;grid-template-columns:repeat({n},1fr)\">{row "title" (·.2.1)}{if textH > 0 then row "text" (·.2.2) else ""}</div>" }
    o.done "timeline" s!"Timeline: {rows.head!.2.1}" w (line + 32 + titleH + textH)

/-- A number such as `107,412` or `3.5`, in hundredths. -/
meta def hundredths (s : String) : Option Nat := match ((s.replace "," "").splitOn ".").map trim with
  | [a] => a.toNat?.map (· * 100)
  | [a, b] => do
    let n ← a.toNat?
    let d ← b.toNat?
    if b.length == 1 then some (n * 100 + d * 10) else if b.length == 2 then some (n * 100 + d) else none
  | _ => none

meta def showNumber (n : Nat) : String := Id.run do
  let s := (toString (n / 100)).toList.reverse
  let mut out : List Char := []
  for (c, i) in s.zipIdx do out := if i > 0 && i % 3 == 0 then c :: ',' :: out else c :: out
  let d := n % 100
  return String.ofList out ++ (if d == 0 then "" else if d % 10 == 0 then s!".{d / 10}" else if d < 10 then s!".0{d}" else s!".{d}")

/-- `sankey`: lines `from -> to : amount`. The width of each band is its amount. The build fails when the amounts that enter
a box are not equal to the amounts that leave it. The first line of each box is the main path, in the color of the deck. `(unit := "millions of dollars")` writes the unit. -/
@[code_block]
public meta def sankey : CodeBlockExpanderOf VizArgs
  | args, str => do
    let g ← graph str
    let some lv := g.levels | throwErrorAt str "These arrows make a loop. A Sankey diagram goes in one direction."
    let w := fl args.width
    let flows ← g.edges.mapM fun (a, b, l) => match hundredths l with
      | some v => if v == 0 then throwErrorAt str "The amount of '{g.nodes[a]!} -> {g.nodes[b]!}' is zero." else pure (a, b, v)
      | none => throwErrorAt str "'{g.nodes[a]!} -> {g.nodes[b]!} : {l}' needs a positive number, for example 107,412 or 3.5."
    let n := g.nodes.size
    let cols := lv.foldl max 0 + 1
    let sum (f : Nat × Nat × Nat → Bool) := flows.foldl (fun s e => if f e then s + e.2.2 else s) 0
    let mut value := #[]
    for i in [0:n] do
      let (a, b) := (sum (·.2.1 == i), sum (·.1 == i))
      if a != b && a != 0 && b != 0 then throwErrorAt str "'{g.nodes[i]!}' receives {showNumber a} and gives {showNumber b}. Add the missing {showNumber (max a b - min a b)}."
      value := value.push (max a b)
    -- A source goes directly before the box that it feeds.
    let mut level := lv
    for i in [0:n] do
      unless flows.any (·.2.1 == i) do
        level := level.set! i ((flows.filter (·.1 == i)).foldl (fun m e => min m lv[e.2.1]!) cols - 1)
    let bar := 22.0
    let least (i : Nat) := fl g.nodes[i]!.length * 10.4 + fl (showNumber value[i]!).length * 11.5 + 8
    let endW := maxF (((List.range n).filter fun i => level[i]! + 1 == cols).map least) + 12
    let head := if args.unit.isEmpty then 0.0 else 34.0
    let hh := 500.0 - head
    let gap := 40.0
    let x (k : Nat) := fl k * (w - endW - bar) / fl (cols - 1)
    let mut scale := 1.0e9
    for k in [0:cols] do
      let mine := (List.range n).filter (level[·]! == k)
      let room := hh - fl mine.length * gap
      if room < 120 then throwErrorAt str "{mine.length} boxes in one column do not fit. Group the small amounts."
      scale := min scale (room / fl (mine.foldl (fun s i => s + value[i]!) 0))
    let size (v : Nat) := max 2 (fl v * scale)
    -- Places: the centers of the boxes follow the bands that enter them.
    let mut y := g.nodes.map fun _ => 0.0
    for k in [0:cols] do
      let mut want := #[]
      for i in [0:n] do if level[i]! == k then
        let into := flows.filter (·.2.1 == i)
        -- A box without an inflow goes to the top, so that its band does not cross the others.
        let mut c := if k == 0 then size value[i]! / 2 + gap + fl want.size else 0
        if let some (p, _, _) := into[0]? then
          -- The place of this band at the side of its source, in the order of the lines.
          let before := flows.foldl (fun (s, stop) e => if stop || (e.1 == p && e.2.1 == i) then (s, true) else (if e.1 == p then s + e.2.2 else s, false)) (0, false)
          c := y[p]! - size value[p]! / 2 + size before.1 + size value[i]! / 2
        want := want.push (i, c, size value[i]! + gap)
      -- Each box starts at its band, or directly below the box above it.
      let mut placed : Array (Nat × Float) := #[]
      let mut free := gap
      for (i, c, t) in want.insertionSort fun a b => a.2.1 < b.2.1 do
        let t := t - gap
        let c := max c (free + t / 2)
        placed := placed.push (i, c); free := c + t / 2 + gap
      -- Keep the column in the picture.
      let low := placed.foldl (fun m (i, c) => min m (c - size value[i]! / 2)) 1.0e9
      let high := placed.foldl (fun m (i, c) => max m (c + size value[i]! / 2)) 0
      let shift := if low < gap then gap - low else if high > hh then max (hh - high) (gap - low) else 0
      for (i, c) in placed do y := y.set! i (c + shift)
    let mut o : Out := {}
    unless args.unit.isEmpty do o := o.box "unit" 0 0 w 26 (esc args.unit)
    let mut usedOut := g.nodes.map fun _ => 0.0
    for (a, b, v) in flows.insertionSort (fun e f => y[e.2.1]! < y[f.2.1]!) do
      let t := size v
      let x1 := x level[a]! + bar; let x2 := x level[b]!
      let y1 := head + y[a]! - size value[a]! / 2 + usedOut[a]! + t / 2
      usedOut := usedOut.set! a (usedOut[a]! + t)
      let up := flows.foldl (fun s e => if e.2.1 == b && y[e.1]! < y[a]! then s + size e.2.2 else s) 0
      let y2 := head + y[b]! - size value[b]! / 2 + up + t / 2
      -- The band of a box without an inflow stays flat until it is past the names in its column.
      let side := level[a]! > 0 && !flows.any (·.2.1 == a)  -- an inflow that joins later is not the main path
      let x0 := if side then x2 - 40 else x1
      let m := (x0 + x2) / 2
      let cls := if !side && (flows.find? (·.1 == a)).any (·.2.1 == b) then "keep" else ""
      o := o.shape s!"<path class=\"band {cls}\" d=\"M{x1} {y1}H{x0}C{m} {y1} {m} {y2} {x2} {y2}\" stroke-width=\"{t}\"><title>{esc g.nodes[a]!} to {esc g.nodes[b]!}: {showNumber v}</title></path>"
    for i in [0:n] do
      let t := size value[i]!
      let x0 := x level[i]!
      let y0 := head + y[i]! - t / 2
      let final := !flows.any (·.1 == i)
      let room := if final && level[i]! + 1 == cols then endW - 12 else if cols > 1 then x 1 - 46 else w
      if least i > room then throwErrorAt str "The name '{g.nodes[i]!}' is too long for its column. Make it shorter."
      o := o.shape s!"<rect class=\"bar\" x=\"{x0}\" y=\"{y0}\" width=\"{bar}\" height=\"{t}\"/>"
      let html := s!"{esc g.nodes[i]!}<b>{showNumber value[i]!}</b>"
      o := if final then o.box "amount side" (x0 + bar + 12) (y0 + t / 2 - 13) room 26 html
        else o.box "amount" x0 (y0 - 31) room 26 html
    o.done "sankey" s!"Sankey diagram: {g.nodes[0]!}" w (head + hh)

namespace Viz
meta def land : String := include_str "world.txt"

/-- Latitude and longitude of a point in the middle of each place. -/
meta def places : List (String × Float × Float) := [
  ("Argentina", (-35.4), (-65.2)), ("Australia", (-25.0), 134.0), ("Austria", 47.6, 14.1), ("Bangladesh", 23.8, 90.3),
  ("Belgium", 50.6, 4.6), ("Brazil", (-10.8), (-53.1)), ("Cambodia", 12.7, 104.9), ("Canada", 56.0, (-106.0)),
  ("Chile", (-33.5), (-70.7)), ("China", 35.0, 103.0), ("Colombia", 3.9, (-73.1)), ("Cuba", 21.9, (-79.0)),
  ("Czech Republic", 49.7, 15.3), ("Denmark", 56.0, 9.5), ("Egypt", 26.5, 29.9), ("Ethiopia", 8.6, 39.6),
  ("Finland", 64.5, 26.3), ("France", 46.6, 2.5), ("Germany", 51.1, 10.4), ("Ghana", 7.9, (-1.2)),
  ("Greece", 39.1, 22.9), ("Hong Kong", 22.4, 114.1), ("Hungary", 47.2, 19.4), ("Iceland", 65.0, (-18.6)),
  ("India", 22.9, 79.6), ("Indonesia", (-2.5), 113.5), ("Iran", 32.6, 54.3), ("Iraq", 33.0, 43.7),
  ("Ireland", 53.2, (-8.1)), ("Israel", 31.4, 35.0), ("Italy", 43.0, 12.5), ("Japan", 36.2, 138.2),
  ("Kazakhstan", 48.0, 67.3), ("Kenya", 0.6, 37.8), ("Malaysia", 3.9, 102.1), ("Mexico", 23.9, (-102.5)),
  ("Morocco", 31.8, (-6.5)), ("Myanmar", 21.2, 96.5), ("Netherlands", 52.2, 5.6), ("New Zealand", (-41.5), 172.8),
  ("Nigeria", 9.6, 8.1), ("Norway", 61.5, 9.0), ("Pakistan", 30.0, 69.3), ("Panama", 8.5, (-80.1)),
  ("Peru", (-9.2), (-74.4)), ("Philippines", 15.5, 121.0), ("Poland", 52.1, 19.4), ("Portugal", 39.6, (-8.0)),
  ("Russia", 61.5, 96.7), ("Saudi Arabia", 24.1, 44.5), ("Singapore", 1.35, 103.8), ("South Africa", (-29.0), 25.1),
  ("South Korea", 36.4, 127.8), ("Spain", 40.2, (-3.6)), ("Sweden", 62.8, 16.7), ("Switzerland", 46.8, 8.2),
  ("Taiwan", 23.7, 121.0), ("Tanzania", (-6.3), 34.8), ("Thailand", 15.1, 101.0), ("Turkey", 39.1, 35.2),
  ("Ukraine", 49.0, 31.4), ("United Arab Emirates", 23.9, 54.3), ("United Kingdom", 53.5, (-1.8)), ("United States", 39.5, (-98.4)),
  ("Venezuela", 7.1, (-66.2)), ("Vietnam", 16.6, 106.5), ("Africa", 3.0, 21.0), ("Asia", 45.0, 90.0),
  ("Central America", 14.8, (-87.5)), ("East Asia", 35.0, 112.0), ("Europe", 50.0, 15.0), ("Middle East", 29.0, 45.0),
  ("North America", 46.0, (-100.0)), ("South America", (-14.6), (-57.6)), ("South Asia", 22.0, 79.0), ("Southeast Asia", 2.0, 111.0)]

/-- Points that are easy to find on the coast of this map: latitude, longitude, and the place in the picture. -/
meta def anchors : List (Float × Float × Float × Float) := [
  ((-34.8), 20.0, 242.6, 231.4), (8.1, 77.5, 306.6, 178.2), ((-55.9), (-67.3), 169.4, 256.0), (25.1, (-81.0), 143.2, 156.2),
  (14.7, (-17.5), 202.8, 171.0), (10.4, 51.4, 277.8, 173.0), ((-10.7), 142.5, 365.4, 202.6), ((-43.6), 146.8, 360.6, 244.6),
  (22.9, (-109.9), 111.4, 158.8), (37.0, (-9.0), 212.4, 140.4), ((-7.1), (-34.8), 191.4, 195.6), (5.9, 80.5, 310.4, 180.8),
  (31.0, 130.7, 359.6, 149.2), (65.0, (-19.0), 216.8, 108.2), (1.3, 103.8, 336.2, 186.6), ((-46.6), 168.5, 380.0, 248.4),
  (59.8, (-43.9), 194.6, 113.4), (23.7, 121.0, 351.6, 158.0), ((-25.6), 45.2, 271.0, 220.0)]

/-- The place of a latitude and longitude in the map picture. -/
meta def project (la lo : Float) : Float × Float := Id.run do
  let fx (a o : Float) := 224.6342 + 1.034 * o + 0.0093 * o * a * a / 1000 - 0.2911 * o * a * a * a * a / 10000000
  let fy (a : Float) := 188.0801 - 1.2843 * a + 0.1221 * a * a * a / 10000
  -- The map is drawn by hand. Correct the formula with its error at the anchors nearby.
  let mut (s, ex, ey) := (0.02, 0.0, 0.0)
  for (a, o, x, y) in anchors do
    let u := 1 / ((a - la) ^ (2 : Float) + (o - lo) ^ (2 : Float) + 25)
    s := s + u; ex := ex + u * (x - fx a o); ey := ey + u * (y - fy a)
  return ((fx la lo + ex / s - 84) * 2.5, (fy la + ey / s - 89) * 2.5)
end Viz

/-- `map`: lines `place : text` or `name @ latitude, longitude : text`. The pins come from coordinates. -/
@[code_block]
public meta def map : CodeBlockExpanderOf VizArgs
  | args, str => do
    let w := fl args.width
    let side := 224.0
    let scale := (w - 2 * side + 24) / 785
    if scale < 0.5 then throwErrorAt str "A map needs a width of 800 or more."
    let mh := 419 * scale
    let mut pins : Array (String × String × Float × Float) := #[]
    for l in lines str.getVersoCodeBlock do
      let (p, text) := label l
      let (name, la, lo) ← match (p.splitOn "@").map trim with
        | [n] => match places.find? (·.1.toLower == n.toLower) with
          | some (_, la, lo) => pure (n, la, lo)
          | none => throwErrorAt str "The place '{n}' is not in the list. Write '{n} @ latitude, longitude : text'."
        | [n, c] => match (c.splitOn ",").map trim with
          | [a, b] =>
            let num (s : String) : Option Float :=
              let (neg, t) := if s.startsWith "-" then (true, (s.drop 1).copy) else (false, s)
              (hundredths t).map fun v => (if neg then -1 else 1) * fl v / 100
            match num a, num b with
            | some a, some b => if a.abs > 90 || b.abs > 180 then throwErrorAt str "'{c}' is not a latitude and a longitude." else pure (n, a, b)
            | _, _ => throwErrorAt str "'{c}' is not a latitude and a longitude, for example 35.68, 139.69."
          | _ => throwErrorAt str "'{c}' is not a latitude and a longitude, for example 35.68, 139.69."
        | _ => throwErrorAt str "'{p}' is not a place."
      let (x, y) := project la lo
      pins := pins.push (name, text, side - 12 + x * scale, y * scale)
    if pins.isEmpty then throwErrorAt str "expected lines 'place : text'."
    let byX := (List.range pins.size).toArray.insertionSort fun a b => pins[a]!.2.2.1 < pins[b]!.2.2.1
    let height (i : Nat) := 46 + fl (if pins[i]!.2.1.isEmpty then 0 else lineCount pins[i]!.2.1 (side - 8)) * 25
    -- Each name goes to the side that gives the shortest lines, if its column has room.
    let total (l : Array Nat) := l.foldl (fun s i => s + height i + 18) 0
    let cost (k : Nat) := (byX.extract 0 k).foldl (fun s i => s + pins[i]!.2.2.1) 0 + (byX.extract k pins.size).foldl (fun s i => s + w - pins[i]!.2.2.1) 0
    let fits := (List.range (pins.size + 1)).filter fun k => total (byX.extract 0 k) ≤ 530 && total (byX.extract k pins.size) ≤ 530
    if fits.isEmpty then throwErrorAt str "{pins.size} places do not fit. Make the texts shorter, or make two slides."
    let half := fits.foldl (fun m k => if cost k < cost m then k else m) fits.head!
    let mut o : Out := {}
    o := o.shape s!"<path class=\"land\" transform=\"translate({side - 12} 0) scale({scale})\" d=\"{land}\"/>"
    let mut h := mh
    let mut tags : Array (Nat × Float × Bool) := #[]
    for (left, mine) in [(true, byX.extract 0 half), (false, byX.extract half pins.size)] do
      let placed := spread (mine.map fun i => (i, pins[i]!.2.2.2, height i + 18))
      let low := placed.foldl (fun m (i, c) => min m (c - height i / 2)) 1.0e9
      let high := placed.foldl (fun m (i, c) => max m (c + height i / 2)) 0
      let shift := if low < 0 then -low else if high > mh then max (mh - high) (-low) else 0
      for (i, c) in placed do
        tags := tags.push (i, c + shift - height i / 2, left)
        h := max h (c + shift + height i / 2)
    for (i, t, left) in tags do
      let (_, _, x, y) := pins[i]!
      let edge := if left then side - 8 else w - side + 8
      o := o.shape s!"<path class=\"lead\" d=\"M{edge} {t + 18}L{x} {y}\"/>"
    for (i, t, left) in tags do
      let (name, text, x, y) := pins[i]!
      let x0 := if left then 0.0 else w - side + 8
      o := o.shape s!"<circle class=\"halo\" cx=\"{x}\" cy=\"{y}\" r=\"15\"/><circle class=\"pin\" cx=\"{x}\" cy=\"{y}\" r=\"6\"/>"
      o := o.box "b brand name" x0 t (side - 8) 36 (esc name)
      unless text.isEmpty do o := o.box "text" x0 (t + 42) (side - 8) (height i - 46) (esc text)
    o.done "map" s!"Map: {", ".intercalate (pins.toList.map (·.1))} (outline from the Shopee deck)" w h
