import VersoSlides
import Slides
import Style

open VersoSlides

def main : IO UInt32 :=
  slidesMain (config := deckConfig) (doc := %doc Slides)
