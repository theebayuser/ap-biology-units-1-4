import VersoSlides

open VersoSlides Verso Output Html

-- `include_str` works only in a library module, not in `Main.lean`.
-- A new CSS or JS file also needs an `input_file` entry and a `needs` entry in `lakefile.toml`.

def baseCss : CssFile where
  filename := "base.css"
  contents := ⟨include_str "base.css"⟩

def themeCss : CssFile where
  filename := "theme.css"
  contents := ⟨include_str "theme.css"⟩

def visualsCss : CssFile where
  filename := "visuals.css"
  contents := ⟨include_str "visuals.css"⟩

def elementsCss : CssFile where
  filename := "elements.css"
  contents := ⟨include_str "elements.css"⟩

def schemesCss : CssFile where
  filename := "schemes.css"
  contents := ⟨include_str "schemes.css"⟩

def deckJs : Html := Lean.Html.raw ("<script>" ++ (include_str "deck.js") ++ "</script>")

def deckConfig : Config where
  theme := "white"
  transition := "fade"
  width := 1280
  height := 720
  margin := 0
  center := false
  controls := false
  progress := false
  extraCss := #[baseCss, visualsCss, elementsCss, themeCss, schemesCss]
  extraHead := #[deckJs]
  outputDir := "_slides"
