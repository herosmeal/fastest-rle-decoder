"""Fastest run-length decoder.

Reads the single input file in /input (one line of letter+count pairs,
e.g. b"a3b2c1\n") and writes the decoded string plus one LF to the
matching file in /output.

Method: one pass over the raw bytes. Digits accumulate the current
count (a digit byte's low nibble is its value); a letter flushes the
previous run and starts the next. For large inputs the runs for counts
up to 64 are precomputed per letter, so flushing is a tuple index
instead of a bytes multiplication; longer runs fall back to
multiplication. No regular expressions: importing re would cost more
CPU than the whole decode. The trailing LF is dropped by slicing, so
the loop only ever sees letters and digits.
"""

# Single-pass byte scan; no regex, to keep startup and decode cost minimal.
import os

name = os.listdir("/input")[0]
with open("/input/" + name, "rb") as f:
    data = f.read()

out = []
append = out.append
count = 0

if len(data) > 8192:
    # runs[i][n] is letter i repeated n times, for n up to 64.
    runs = tuple(
        tuple(bytes([97 + i]) * n for n in range(65)) for i in range(26)
    )
    # Dummy current run: flushing it before the first letter appends
    # b"" (count is still 0), so the loop needs no first-pair check.
    cur = (b"",) * 65
    for b in data[:-1]:
        if b < 97:  # digit
            count = count * 10 + (b & 15)
        else:  # letter: flush previous run, start a new one
            try:
                append(cur[count])
            except IndexError:
                append(cur[1] * count)
            cur = runs[b - 97]
            count = 0
    try:
        append(cur[count])
    except IndexError:
        append(cur[1] * count)
else:
    # Small input: building the run table would cost more than it
    # saves, so multiply directly.
    letters = tuple(bytes([97 + i]) for i in range(26))
    cur = b""
    for b in data[:-1]:
        if b < 97:  # digit
            count = count * 10 + (b & 15)
        else:  # letter
            append(cur * count)
            cur = letters[b - 97]
            count = 0
    append(cur * count)

append(b"\n")
with open("/output/" + name[:-2] + "out", "wb") as f:
    f.write(b"".join(out))
