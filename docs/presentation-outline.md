# 25% progress presentation

### slide 1 - title

KRYPT//ON - my NEA project, 25% progress
a terminal-style desktop app for encrypting messages and (later) breaking ciphers

### slide 2 - the problem

- cryptography is taught as theory and separate little websites
- you never see what happens inside the cipher
- i want one place where you can encrypt a message, watch it happen, and later try to break it

### slide 3 - what i have built so far

- a working desktop app (python + PySide6)
- caesar cipher: encrypt and decrypt
- vigenere cipher: encrypt and decrypt
- a play button that steps through the message one letter at a time
- the caesar wheel and the vigenere key tape
- an error message if the vigenere key is empty

not done yet: substitution cipher, the attacks (brute force, frequency analysis, hill climbing)
and the experiments part.

### slide 4 - how it works

- one python file: the two cipher functions at the top, the window and drawing below
- caesar and vigenere both give back the new text AND a list of steps - one for every character
- the screen just draws those steps, so the picture is the actual algorithm
- the wheel shows the shifted alphabet, the key tape shows the repeated keyword

### slide 5 - what it looks like (demo)

show evidence 10 - caesar: type a message, the output changes, press play and the highlighted
box walks through the message (in -> +7 -> out) and the wheel turns
show evidence 11 - vigenere: same thing, the key letter is different each time (L+11, E+4, M+12...)
show evidence 12 - vigenere decrypt: goes back to the original message
show evidence 13 - empty key gives an error message

### slide 6 - the problems i hit

- evidence 01: first console version worked on one word (hello -> olssv)
- evidence 02: put a space in -> ValueError: list.index(x): x not in list (i hadn't handled spaces)
- evidence 03: added an if for spaces -> IndexError: list index out of range (a letter near z falls off the alphabet list)
- evidence 04: fixed with (index + shift) % 26 - it wraps round the alphabet
- evidence 05: vigenere first try gave wrong letters after spaces (lxfopv mh oeib instead of lxfopv ef rnhr)
- evidence 06: tried key[i] -> IndexError: string index out of range once the message is longer than the key
- evidence 07: fixed - the key only moves on letters, key[n % len(key)] repeats it
- evidence 08: first GUI attempt, no layout, widgets stacked on top of each other
- evidence 09: redid the window with layouts, readable
- evidence 09b: added the vigenere + decrypt side

### slide 7 - sources

- stackoverflow: caesar cipher alphabet list shift (the % 26 fix)
- stackoverflow: repeat string to a certain length (stretching the key)
- stackoverflow: vigenere index out of range (repeating the key)
- python docs: ord and chr
- Qt for Python docs (layouts, styling)

full links in sources.md

### slide 8 - testing so far

- encrypt then decrypt gives the original message back (both ciphers)
- attackatdawn + lemon gives lxfopvefrnhr (the known example)
- spaces and punctuation stay put
- empty key shows an error instead of a traceback
- play stops at the end of the message

### slide 9 - next

1. substitution cipher
2. caesar brute force (all 25 shifts ranked)
3. frequency analysis + pattern analysis
4. hill climbing for substitution
5. vigenere key length and column cracking
6. the experiment bench to compare attacks
