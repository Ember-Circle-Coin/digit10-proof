# Digit-10 ring, tested

Digit map: J=0 B=1 O=2 G=3 R=4 Y=5 W=6 P=7 T=8 L=9
Ring rule: lowercase marks = more coming, the last mark is UPPERCASE = end. No separator.

| Input | Ring |
|-------|------|
| 123   | boG  |
| 369   | gwL  |
| 2026  | ojoW |

Decode reverses it: `Decode boG` gives 123.

## Verify the file
SHA-256 of cinder_final.py:
07D3426CA7159BE42D05D60A068ADDE17987B8D24D2CFB9237E40C1C570C2C15

    Get-FileHash cinder_final.py -Algorithm SHA256

## What this is
The encode/decode handler in `muscore_command_reply` runs before the language model is called. It is a fixed table, so there is no model guessing.
Requires muscore_engine.py and muscore_codec.py (both in this repo).

## What this is not
The login password is read from the CINDER_PASS environment variable. Running the full Cinder app also needs Flask and a local Ollama model. This repo's claim is limited to the Digit-10 encode and decode above.
