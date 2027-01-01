# sources i used

i only used these for the specific bits i got stuck on, the rest was trial and error in the code.

## wrapping the caesar shift round the alphabet

- **stackoverflow — "Caesar cipher shifts the letters in an alphabet list incorrectly"**
  https://stackoverflow.com/questions/78911125/caesar-cipher-shifts-the-letters-in-an-alphabet-list-incorrectly
  → the answer is basically: use `% 26` so the index loops back to the start instead of going
  out of range. this is what fixed error 03.

## repeating the vigenere keyword

- **stackoverflow — "Repeat string to a certain length"**
  https://stackoverflow.com/questions/3391076/repeat-string-to-a-certain-length
  → `(key * (length // len(key) + 1))[:length]` for stretching the key over the message.
  i used this for my first try (05) — the stretch was right, the problem was that spaces were
  eating key letters too.
- **stackoverflow — "Python3 - index out of range (Vigenere Cipher)"**
  https://stackoverflow.com/questions/35185307/python3-index-out-of-range-vigenere-cipher
  → the same thing i hit in 06. to repeat the key i ended up doing something simpler:
  a counter that only goes up on real letters and then `key[count % len(key)]`.

## letters to numbers

- **python docs — `ord()`** https://docs.python.org/3/library/functions.html#ord
- **python docs — `chr()`** https://docs.python.org/3/library/functions.html#chr
  → lets me do `ord(letter) - ord("A")` to get 0-25 instead of keeping a big list of the
  alphabet. my first version had the big list and it was so much harder to read.

## the interface

- **Qt for Python docs** https://doc.qt.io/qtforpython-6/
  → layouts (QVBoxLayout / QHBoxLayout), signals and slots (`textChanged`, `clicked`), and
  stylesheets to make it dark + monospace.
- **Qt stylesheet reference** https://doc.qt.io/qt-6/stylesheet-reference.html
  → the colours / borders / slider styling.
