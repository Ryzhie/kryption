# KRYPT//ON - 25% progress

this is the first part of my NEA project - the encryption / decryption side of the app.

what it does right now:

- caesar cipher: encrypt and decrypt a message with a shift from 1 to 25
- vigenere cipher: encrypt and decrypt with a keyword that repeats
- shows every letter getting changed one at a time - press play and the highlighted box moves through the message. the caesar wheel shows the alphabet shift and the vigenere key tape shows the keyword stretched over the message
- spaces and punctuation stay as they are
- if the vigenere key has no letters in it, it shows an error message instead of crashing

how to run it:

    pip install -r requirements.txt
    python3 krypt_on.py

still to do (the other 75%):

- monoalphabetic substitution cipher
- brute force for caesar
- frequency analysis + pattern analysis
- hill climbing for substitution
- vigenere key length + column cracking
- the experiment part to compare the attacks
- saving experiments
