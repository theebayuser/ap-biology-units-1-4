module

public import VersoSlides
public meta import VersoSlides
public meta import Verso.Doc.Elab

open Lean Verso Doc Elab ArgParse

/-! Layout elements: `equation`, `tiles`, `chain`, `linked`, `phases`, `tabcards`, `hub`, `layers`, `matrix`, `change`,
`plane`, `levels`, `spans`, `spine`, `parts`. Each one is a code block that holds only the content, one item in each line, with
` | ` between the cells. `> ` before a line marks the point: the one item that gets the point color. `elements.css` has the design.
Math is written as in Verso: a dollar sign, then the formula between backticks. `@images/a.png` puts a picture or a logo in a cell. -/

public meta structure ElArgs where
  width : Nat := 1118
  steps : Bool := false
  unit : String := ""
  top : Nat := 5
  x : String := ""
  y : String := ""
  grid : Nat := 0

section
variable [Monad m] [MonadError m] [MonadLiftT CoreM m]
public meta instance : FromArgs ElArgs m where
  fromArgs := (fun w s u t x y g => { width := w.getD 1118, steps := s, unit := u.getD "", top := t.getD 5, x := x.getD "", y := y.getD "", grid := g.getD 0 })
    <$> .named `width .nat true <*> .flag `steps false <*> .named `unit .string true <*> .named `top .nat true
    <*> .named `x .string true <*> .named `y .string true <*> .named `grid .nat true
end

namespace El

meta def esc (s : String) : String :=
  (((s.replace "&" "&amp;").replace "<" "&lt;").replace ">" "&gt;").replace "\"" "&quot;"
meta def trim (s : String) : String := s.trimAscii.copy

/-- The path in a word such as `@images/a.png`. -/
meta def picture (w : String) : Option String :=
  let f := (w.drop 1).copy
  if w.startsWith "@" && [".png", ".svg", ".jpg", ".jpeg", ".webp", ".gif"].any (f.toLower.endsWith ·) then some f else none

meta def fileName (f : String) : String := (f.splitOn "/").getLast!

/-- Text without math. A word `@images/a.png` becomes the picture. -/
meta def plain (s : String) : String := " ".intercalate ((s.splitOn " ").map fun w => match picture w with
  | some f => s!"<img class=\"mark\" src=\"images/{esc (fileName f)}\" alt=\"{esc ((((fileName f).splitOn ".").head!.replace "-" " ").replace "_" " ")}\">"
  | none => esc w)

/-- Text with math: each part between `` $` `` and `` ` `` becomes a formula. -/
meta def rich (s : String) : String := match s.splitOn "$`" with
  | [] => ""
  | a :: r => plain a ++ String.join (r.map fun p => match p.splitOn "`" with
    | f :: rest => s!"<code class=\"math inline\">{esc f}</code>{plain ("`".intercalate rest)}"
    | [] => "")

meta structure Item where
  point : Bool
  cells : List String

meta instance : Inhabited Item := ⟨⟨false, []⟩⟩
meta def Item.at (i : Item) (k : Nat) : String := i.cells.getD k ""

meta def strip (s : String) : Bool × String :=
  let s := trim s
  if s.startsWith ">" then (true, trim (s.drop 1).copy) else (false, s)

meta def item (l : String) : Item := let (p, s) := strip l; ⟨p, (s.splitOn "|").map trim⟩

/-- The items of a block. The build stops when the number of items or cells is wrong, or when more than one item is the point. -/
meta def items (str : VersoCodeBlock) (form : String) (cells : Nat × Nat) (count : Nat × Nat) : DocElabM (Array Item) := do
  let r := (((str.getVersoCodeBlock.splitOn "\n").filter (!·.trimAscii.isEmpty)).map item).toArray
  for i in r do
    if i.cells.length < cells.1 || i.cells.length > cells.2 then throwErrorAt str "'{" | ".intercalate i.cells}' does not have the form '{form}'."
  if r.size < count.1 || r.size > count.2 then throwErrorAt str "This element takes {count.1} to {count.2} lines, and this one has {r.size}. Divide the content, or use a different element."
  if (r.filter (·.point)).size > 1 then throwErrorAt str "Only one line can be the point ('>')."
  return r

meta def p (cls s : String) : String := if s.isEmpty then "" else s!"<p class=\"{cls}\">{rich s}</p>"
/-- Parts between semicolons become paragraphs. -/
meta def ps (cls s : String) : String := String.join ((s.splitOn ";").map (p cls ∘ trim))

/-- The classes of item `k`: the point, and the reveal.js step. -/
meta def cls (a : ElArgs) (i : Item) (k : Nat) (c : String := "i") : String :=
  c ++ (if i.point then " pt" else "") ++ (if a.steps && k > 0 then " fragment" else "")

meta def draw (a : ElArgs) (str : VersoCodeBlock) (kind name html : String) (style : String := "") : DocElabM Term := do
  let name := " ".intercalate ((name.splitOn " ").map fun w => ((picture w).map fileName).getD w)
  let html := Lean.Html.raw s!"<div class=\"el el-{kind}\" data-drawn=\"{esc name}\" style=\"width:{a.width}px;{style}\">{html}</div>"
  let files := ((str.getVersoCodeBlock.split (fun c => c.isWhitespace || c == '|' || c == ';')).toList.filterMap (picture ·.copy)).eraseDups
  let drawing ← ``(Verso.Doc.Block.other (VersoSlides.BlockExt.ofHtml $(quote html)) #[])
  if files.isEmpty then return drawing
  for f in files do
    unless ← System.FilePath.pathExists f do throwErrorAt str "There is no picture '{f}'. The path starts at the folder of the deck."
    if files.any fun g => g != f && fileName g == fileName f then throwErrorAt str "Two pictures have the name '{fileName f}'. Change one name."
  -- Verso copies only the pictures of its own image element, so each file is also in a hidden block.
  let copies ← files.toArray.mapM fun f => ``(Verso.Doc.Inline.other (VersoSlides.InlineExt.image (VersoSlides.ImgSrc.projectRelative $(quote f)) "" none none none) #[])
  ``(Verso.Doc.Block.concat #[$drawing, Verso.Doc.Block.other (VersoSlides.BlockExt.wrap #[("class", "el-src")]) #[Verso.Doc.Block.para #[$copies,*]]])

/-- A number such as `-1,200` or `3.5`, in thousandths. Signs of money are ignored. -/
meta def number (s : String) : Option Int := do
  let s := (((s.replace "," "").replace "$" "").replace " " "").replace "−" "-"
  let (sign, s) := if s.startsWith "-" then (-1, (s.drop 1).copy) else if s.startsWith "+" then (1, (s.drop 1).copy) else (1, s)
  match s.splitOn "." with
  | [a] => return sign * (← a.toNat?) * 1000
  | [a, b] => if b.length > 3 then none else return sign * ((← a.toNat?) * 1000 + (← b.toNat?) * 10 ^ (3 - b.length))
  | _ => none

meta def need (str : VersoCodeBlock) (s : String) : DocElabM Int := match number s with
  | some n => pure n
  | none => throwErrorAt str "'{s}' is not a number with at most three decimals."

/-- Thousandths as text. -/
meta def shown (n : Int) : String :=
  let (a, r) := (n.natAbs / 1000, n.natAbs % 1000)
  let d := ((toString (1000 + r)).drop 1).copy
  let d := ((d.dropEndWhile (· == '0'))).copy
  (if n < 0 then "−" else "") ++ toString a ++ (if d.isEmpty then "" else "." ++ d)

meta def share (n whole : Int) : Float := Float.ofInt n * 100 / Float.ofInt (max whole 1)

/-- The place of a name in the header. -/
meta def find (str : VersoCodeBlock) (names : List String) (s : String) : DocElabM Nat := match names.findIdx? (· == s) with
  | some k => pure k
  | none => throwErrorAt str "'{s}' is not in the first line: {", ".intercalate names}."

end El
open El

/-- `equation`: the first line is the result, each later line starts with `=`, `+`, `-`, `*` or `/`. Form: `value | label`.
When each value is a number and one operator is used, the build checks the result. -/
@[code_block]
public meta def equation : CodeBlockExpanderOf ElArgs
  | a, str => do
    let raw := ((str.getVersoCodeBlock.splitOn "\n").map trim).filter (!·.isEmpty)
    let first :: rest := raw | throwErrorAt str "An equation needs a result and its parts."
    let mut terms : Array (String × Item) := #[("", item first)]
    for l in rest do
      let op := (l.take 1).copy
      unless ["=", "+", "-", "*", "/"].contains op do throwErrorAt str "'{l}' must start with =, +, -, * or /."
      terms := terms.push (op, item (l.drop 1).copy)
    if terms.size < 3 || terms.size > 5 then throwErrorAt str "An equation has 3 to 5 values, and this one has {terms.size}."
    for (_, i) in terms do unless i.cells.length == 2 do throwErrorAt str "Each line has the form 'value | label'."
    let ops := (terms.toList.drop 2).map (·.1)
    if let some vs := terms.toList.mapM fun t => number (t.2.at 0) then
      if let total :: v :: more := vs then
        let want := if ops.all (· == "*") then some (more.foldl (fun x y => x * y / 1000) v) else if ops.all (· == "+") then some (more.foldl (· + ·) v)
          else if ops.all (· == "-") then some (more.foldl (· - ·) v) else none
        if let some w := want then if w != total then throwErrorAt str "The parts give {shown w}, and the first line says {shown total}."
    let sign (o : String) := match o with | "*" => "×" | "/" => "÷" | "-" => "−" | o => o
    let html := String.join (terms.toList.zipIdx.map fun ((o, i), k) =>
      s!"<div class=\"{cls a i k "term"}\">{if o.isEmpty then "" else s!"<b class=\"op\">{sign o}</b>"}<div class=\"i\">{p "v" (i.at 0)}{p "t" (i.at 1)}</div></div>")
    draw a str "equation" s!"Equation: {terms[0]!.2.at 1}" html

/-- `tiles`: `value | label | comparison`. The comparison is necessary: a number alone has no meaning. -/
@[code_block]
public meta def tiles : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "value | label | comparison" (3, 3) (2, 4)
    draw a str "tiles" s!"Tiles: {r[0]!.at 1}" (String.join (r.toList.zipIdx.map fun (i, k) =>
      s!"<div class=\"{cls a i k}\">{p "v" (i.at 0)}{p "h" (i.at 1)}{p "t" (i.at 2)}</div>"))

/-- `chain`: `statement | reason`, from left to right. Each statement follows from the one before it. -/
@[code_block]
public meta def chain : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "statement | reason" (1, 2) (2, 4)
    draw a str "chain" s!"Chain: {r[0]!.at 0}" (String.join (r.toList.zipIdx.map fun (i, k) =>
      s!"<div class=\"{cls a i k}\">{p "h" (i.at 0)}{ps "t" (i.at 1)}</div>"))

/-- `linked`: the first line holds the column names, each later line one cell for each column. An arrow joins the cells of a row. -/
@[code_block]
public meta def linked : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "column | column | column" (2, 4) (2, 6)
    let n := r[0]!.cells.length
    let mut html := String.join (r[0]!.cells.zipIdx.map fun (c, k) => (if k > 0 then "<span></span>" else "") ++ p "h" c)
    for (i, k) in r.toList.zipIdx.drop 1 do
      unless i.cells.length == n do throwErrorAt str "'{" | ".intercalate i.cells}' has {i.cells.length} cells, and the first line has {n}."
      for (c, j) in i.cells.zipIdx do
        if j > 0 then html := html ++ s!"<span class=\"{cls a i (k - 1) "to"}\"></span>"
        html := html ++ s!"<div class=\"{cls a i (k - 1)}{if j + 1 == n then " last" else ""}\">{p "t" c}</div>"
    draw a str "linked" s!"Linked columns: {" to ".intercalate r[0]!.cells}" html s!"grid-template-columns:{" 48px ".intercalate (List.replicate n "minmax(0,1fr)")}"

/-- `phases`: `name | time | work; work | test`. The test is the gate at the end of the phase, and it can be absent. -/
@[code_block]
public meta def phases : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | time | work; work | test" (3, 4) (2, 4)
    draw a str "phases" s!"Phases: {", ".intercalate (r.toList.map (·.at 0))}" (String.join (r.toList.zipIdx.map fun (i, k) =>
      s!"<div class=\"{cls a i k}\"><div class=\"head\">{p "h" (i.at 0)}{p "t" (i.at 1)}</div><div class=\"work\">{ps "w" (i.at 2)}</div>{if (i.at 3).isEmpty then "<span></span>" else s!"<div class=\"gate\">{p "t" (i.at 3)}</div>"}</div>"))
      s!"grid-template-columns:repeat({r.size},minmax(0,1fr))"

/-- `tabcards`: `tab | title | text; text`. Each card has a colored tab behind it. -/
@[code_block]
public meta def tabcards : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "tab | title | text; text" (2, 3) (2, 4)
    draw a str "tabcards" s!"Cards: {", ".intercalate (r.toList.map (·.at 1))}" (String.join (r.toList.zipIdx.map fun (i, k) =>
      s!"<div class=\"{cls a i k}\">{p "tab" (i.at 0)}<div class=\"card\">{p "h" (i.at 1)}{ps "w" (i.at 2)}</div></div>"))

/-- `hub`: the first line is the center, each later line is `name | text | score`. The text and the score can be empty. -/
@[code_block]
public meta def hub : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | text | score" (1, 3) (4, 7)
    let n := r.size - 1
    let mut html := ""
    for (i, k) in r.toList.zipIdx.drop 1 do
      let t := (k - 1).toFloat * 2 * 3.14159265 / n.toFloat - 3.14159265 / 2
      html := html ++ s!"<div class=\"{cls a i (k - 1) "spoke"}\" style=\"--c:{t.cos};--s:{t.sin}\"><span class=\"ray\"></span><div class=\"at\"><div class=\"i\">{p "h" (i.at 0)}{p "t" (i.at 1)}</div>{p "score" (i.at 2)}</div></div>"
    draw a str "hub" s!"Hub: {r[0]!.at 0}" (html ++ s!"<div class=\"center\">{p "h" (r[0]!.at 0)}</div>")

/-- `layers`: `over | text` is a layer above all the steps, `step | name | text` is one step, `end | text` is the result at the tip. -/
@[code_block]
public meta def layers : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "over | text, step | name | text, or end | text" (2, 3) (4, 9)
    let pick (s : String) := r.toList.filter (·.at 0 == s)
    let (over, step, tip) := (pick "over", pick "step", pick "end")
    if over.length + step.length + tip.length != r.size then throwErrorAt str "Each line starts with 'over', 'step' or 'end'."
    if step.length < 2 || step.length > 5 || over.length > 3 || tip.length != 1 then throwErrorAt str "This element takes 0 to 3 'over' lines, 2 to 5 'step' lines and one 'end' line."
    draw a str "layers" s!"Layers: {tip[0]!.at 1}" (s!"<div class=\"body\">{String.join (over.map fun i => s!"<div class=\"{cls a i 0 "over"}\">{p "h" (i.at 1)}</div>")}<div class=\"row\">" ++
      String.join (step.zipIdx.map fun (i, k) => s!"<div class=\"{cls a i k}\">{p "h" (i.at 1)}{ps "t" (i.at 2)}</div>") ++ s!"</div></div><div class=\"tip\">{p "h" (tip[0]!.at 1)}</div>")

/-- `matrix (x := "...") (y := "...")`: four lines `name | text`: top left, top right, bottom left, bottom right. -/
@[code_block]
public meta def matrix : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | text" (1, 2) (4, 4)
    if a.x.isEmpty || a.y.isEmpty then throwErrorAt str "A matrix needs the names of both axes: (x := \"...\") (y := \"...\")."
    draw a str "matrix" s!"Matrix: {a.y} by {a.x}" (s!"<p class=\"axis y\">{rich a.y}</p><div class=\"cells\">" ++
      String.join (r.toList.zipIdx.map fun (i, k) => s!"<div class=\"{cls a i k}\">{p "h" (i.at 0)}{ps "t" (i.at 1)}</div>") ++ s!"</div><p class=\"axis x\">{rich a.x}</p>")

/-- `change (unit := "...")`: the first line is the start, `name | +n` and `name | -n` are steps, and `name | =n` is a total.
The build stops when a total does not agree with the steps. -/
@[code_block]
public meta def change : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | +number, -number or =number" (2, 2) (3, 8)
    let mut bars : Array (Item × String × Int × Int × String) := #[]
    let mut level : Int := 0
    for (i, k) in r.toList.zipIdx do
      let s := i.at 1
      if k == 0 || s.startsWith "=" then
        let n ← need str (if s.startsWith "=" then (s.drop 1).copy else s)
        if k > 0 && n != level then throwErrorAt str "'{i.at 0}' is {shown n}, and the steps give {shown level}."
        level := n
        bars := bars.push (i, "total", 0, n, shown n)
      else
        unless s.startsWith "+" || s.startsWith "-" do throwErrorAt str "'{s}' must start with +, - or =."
        let n ← need str s
        bars := bars.push (i, if n < 0 then "down" else "up", min level (level + n), max level (level + n), (if n < 0 then "" else "+") ++ shown n)
        level := level + n
      if level < 0 then throwErrorAt str "The value becomes negative at '{i.at 0}'."
    let top := bars.foldl (fun m b => max m b.2.2.2.1) 1
    let mut html := ""
    let mut lv : Int := 0
    for ((i, kind, lo, hi, txt), k) in bars.toList.zipIdx do
      lv := if kind == "down" then lo else hi
      let link := if k + 1 < bars.size then s!"<span class=\"link\" style=\"bottom:{share lv top}%\"></span>" else ""
      html := html ++ s!"<div class=\"{cls a i k} {kind}\"><div class=\"plot\"><div class=\"bar\" style=\"bottom:{share lo top}%;height:{share (hi - lo) top}%\"></div><p class=\"v\" style=\"bottom:calc({share hi top}% + 6px)\">{esc txt}</p>{link}</div>{p "t" (i.at 0)}</div>"
    draw a str "change" s!"Change: {r[0]!.at 0} to {r.back!.at 0}" ((if a.unit.isEmpty then "" else s!"<p class=\"unit\">{rich a.unit}</p>") ++ html)

/-- `plane (x := "...") (y := "...")`: items on two axes. `name | x | y` puts the name at the point. `code | x | y | text` puts the
code in a circle and the text in a list. The values are 0 to 100, or 1 to n with `(grid := n)`, which draws filled cells. -/
@[code_block]
public meta def plane : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | x | y, or code | x | y | text" (3, 4) (2, 8)
    if a.x.isEmpty || a.y.isEmpty then throwErrorAt str "A plane needs the names of both axes: (x := \"...\") (y := \"...\")."
    if a.grid == 1 || a.grid > 5 then throwErrorAt str "The grid has 2 to 5 cells on each side."
    let key := r.any (·.cells.length == 4)
    if key && !r.all (·.cells.length == 4) then throwErrorAt str "Give a text for each code, or for none."
    let top : Int := if a.grid > 0 then a.grid * 1000 else 100000
    let mut html := ""
    if a.grid > 0 then
      let n := a.grid
      for row in List.range n do for col in List.range n do
        html := html ++ s!"<span class=\"cell\" style=\"--f:{(col + (n - 1 - row)) * 60 / (2 * n - 2)}%\"></span>"
      html := s!"<div class=\"cells\" style=\"grid-template-columns:repeat({n},1fr)\">{html}</div>"
    let mut seen : List (String × Nat) := []
    let same (i : Item) := s!"{i.at 1} {i.at 2}"
    for (i, k) in r.toList.zipIdx do
      let (x, y) := (← need str (i.at 1), ← need str (i.at 2))
      let low : Int := if a.grid > 0 then 1000 else 0
      if x < low || y < low || x > top || y > top then throwErrorAt str "'{i.at 0}' is outside the axes: the values are {shown low} to {shown top}."
      let all := (r.filter (same · == same i)).size
      let mine := (seen.filter (·.1 == same i)).length
      seen := (same i, 0) :: seen
      if all > 2 || (all > 1 && a.grid == 0) then throwErrorAt str "Too many items are at {i.at 1}, {i.at 2}."
      let half := if a.grid > 0 then 500 else 0
      let shift := if all == 2 then (if mine == 0 then -23 else 23) else 0
      html := html ++ s!"<div class=\"{cls a i k} {if key then "code" else "dot"}{if share x top > 68 then " left" else ""}\" style=\"left:calc({share (x - half) top}% + {toString (shift : Int)}px);bottom:{share (y - half) top}%\">{p "t" (i.at 0)}</div>"
    let list := if key then s!"<div class=\"key\">{String.join (r.toList.zipIdx.map fun (i, k) => s!"<div class=\"{cls a i k "row"}\">{p "c" (i.at 0)}{p "w" (i.at 3)}</div>")}</div>" else ""
    draw a str (if key then "plane keyed" else "plane") s!"Plane: {a.y} by {a.x}" s!"<p class=\"axis y\">{rich a.y}</p><div class=\"plot\">{html}</div><p class=\"axis x\">{rich a.x}</p>{list}"

/-- `levels (top := 5)`: the first line holds the column names, each later line is `name | number | number`. A larger number fills its cell more. -/
@[code_block]
public meta def levels : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | number | number" (2, 7) (3, 8)
    let n := r[0]!.cells.length
    let mut html := String.join (r[0]!.cells.map fun c => if c.isEmpty then "<span></span>" else p "h" c)
    for (i, k) in r.toList.zipIdx.drop 1 do
      unless i.cells.length == n do throwErrorAt str "'{" | ".intercalate i.cells}' has {i.cells.length} cells, and the first line has {n}."
      html := html ++ s!"<p class=\"{cls a i (k - 1) "name"}\">{rich (i.at 0)}</p>"
      for c in i.cells.drop 1 do
        let v ← need str c
        if v < 0 || v > a.top * 1000 then throwErrorAt str "'{c}' is not between 0 and {a.top}. Set (top := n) for a different scale."
        html := html ++ s!"<p class=\"{cls a i (k - 1) "cell"}\" style=\"--f:{share (v * 6 / 10) (a.top * 1000)}%\">{shown v}</p>"
    draw a str "levels" s!"Levels: {", ".intercalate (r[0]!.cells.drop 1)}" html s!"grid-template-columns:minmax(0,1.6fr) repeat({n - 1},minmax(0,1fr))"

/-- `spans`: the first line holds the units of time, each later line is `name | first | last | text`. The bar covers these units. -/
@[code_block]
public meta def spans : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name | first | last | text" (3, 12) (2, 8)
    let units := r[0]!.cells
    let mut html := s!"<span></span>{String.join (units.map (p "unit"))}"
    for (i, k) in r.toList.zipIdx.drop 1 do
      if i.cells.length > 4 then throwErrorAt str "'{" | ".intercalate i.cells}' does not have the form 'name | first | last | text'."
      let (f, l) := (← find str units (i.at 1), ← find str units (i.at 2))
      if l < f then throwErrorAt str "'{i.at 0}' ends before it starts."
      html := html ++ s!"<p class=\"{cls a i (k - 1) "name"}\" style=\"grid-row:{k + 1}\">{rich (i.at 0)}</p><span class=\"lane\" style=\"grid-row:{k + 1}\"></span><div class=\"{cls a i (k - 1)}\" style=\"grid-area:{k + 1}/{f + 2}/{k + 2}/{l + 3}\">{p "t" (i.at 3)}</div>"
    draw a str "spans" s!"Spans: {", ".intercalate ((r.toList.drop 1).map (·.at 0))}" html s!"grid-template-columns:250px repeat({units.length},minmax(0,1fr))"

/-- `spine`: the first line holds the units of time, each later line is `above | first | last | text; text` or `below | ...`.
A bracket joins the text to its units. -/
@[code_block]
public meta def spine : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "above | first | last | text" (3, 8) (2, 7)
    let units := r[0]!.cells
    let mut html := String.join (units.zipIdx.map fun (u, k) => s!"<div class=\"unit\" style=\"grid-area:2/{k + 1}\">{p "h" u}</div>")
    let mut used : List (String × Nat) := []
    for (i, k) in r.toList.zipIdx.drop 1 do
      let side := i.at 0
      unless i.cells.length == 4 && (side == "above" || side == "below") do throwErrorAt str "'{" | ".intercalate i.cells}' does not have the form 'above | first | last | text'."
      let (f, l) := (← find str units (i.at 1), ← find str units (i.at 2))
      if l < f then throwErrorAt str "'{i.at 3}' ends before it starts."
      for u in List.range' f (l + 1 - f) do
        if used.contains (side, u) then throwErrorAt str "Two brackets are {side} '{units[u]!}'. Put one on the other side."
        used := (side, u) :: used
      html := html ++ s!"<div class=\"{cls a i (k - 1)} {side}\" style=\"grid-area:{if side == "above" then 1 else 3}/{f + 1}/auto/{l + 2}\">{ps "t" (i.at 3)}</div>"
    draw a str "spine" s!"Spine: {units.head!} to {units.getLast!}" html s!"grid-template-columns:repeat({units.length},minmax(0,1fr))"

/-- `parts`: the parts of the talk, one in each line. On a cover it stands at the right, in the place of the object. -/
@[code_block]
public meta def parts : CodeBlockExpanderOf ElArgs
  | a, str => do
    let r ← items str "name" (1, 1) (2, 5)
    draw { a with width := min a.width 400 } str "parts" "Parts of the talk" (String.join (r.toList.zipIdx.map fun (i, k) =>
      s!"<div class=\"{cls a i k}\"><p class=\"c\">{k + 1}</p>{p "w" (i.at 0)}</div>"))
