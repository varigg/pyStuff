"""Three implementations of `tail -n`, from naive to seek-based.

Each function returns the last `window` lines of a file (without trailing
newlines). They differ in how much of the file they touch:

- tail_deque:    read the whole file forwards, keep a bounded deque.
- tail_buffered: read fixed-size chunks backwards from the end of the file
                 until enough newlines have been collected.
- tail_doubling: re-read an end-relative span that doubles in size until it
                 contains enough newlines.

Unlike GNU tail, line endings are normalized: CRLF input yields plain lines.
"""

import argparse
import os
from collections import deque

BUFSIZ = 1024


def tail_buffered(fname: str, window: int) -> list[str]:
    """Collect fixed-size chunks backwards from EOF until `window` lines are seen."""
    # end-relative seek only works in binary mode
    with open(fname, "rb") as f:
        f.seek(0, os.SEEK_END)
        fsize = f.tell()
        data = b""
        pos = -1
        done = False
        while not done:
            offset = pos * BUFSIZ
            if fsize + offset <= 0:
                # the next chunk would reach past the start of the file:
                # read whatever is left before the already-collected data
                f.seek(0)
                newdata = f.read(fsize + offset + BUFSIZ)
                done = True
            else:
                f.seek(offset, os.SEEK_END)
                newdata = f.read(BUFSIZ)
            data = newdata + data
            if data.count(b"\n") >= window:
                done = True
            pos -= 1
        return [line.decode(errors="replace") for line in data.splitlines()[-window:]]


def tail_doubling(fname: str, window: int) -> list[str]:
    """Re-read an end-relative span, doubling its size until it holds `window` lines."""
    # end-relative seek only works in binary mode
    with open(fname, "rb") as f:
        f.seek(0, os.SEEK_END)
        fsize = f.tell()
        span = BUFSIZ
        while True:
            if span >= fsize:
                f.seek(0)
                data = f.read()
            else:
                f.seek(-span, os.SEEK_END)
                data = f.read(span)
            if span >= fsize or data.count(b"\n") >= window:
                break
            span *= 2
        return [line.decode(errors="replace") for line in data.splitlines()[-window:]]


def tail_deque(fname: str, window: int) -> list[str]:
    """Read the file forwards, keeping only the last `window` lines in memory."""
    q: deque[str] = deque(maxlen=window)
    with open(fname) as f:
        # iterate the file object directly: a bounded deque over a line
        # iterator keeps memory at O(window) regardless of file size
        for line in f:
            q.append(line.rstrip("\n"))
    return list(q)


IMPLEMENTATIONS = {
    "buffer": tail_buffered,
    "doubling": tail_doubling,
    "deque": tail_deque,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the last N lines of a file.")
    parser.add_argument("file", help="file to read")
    parser.add_argument(
        "-n", "--lines", type=int, default=10, help="number of lines to print (default: 10)"
    )
    parser.add_argument(
        "-i",
        "--impl",
        choices=IMPLEMENTATIONS,
        default="deque",
        help="implementation to use (default: deque)",
    )
    args = parser.parse_args()
    if args.lines < 1:
        parser.error("--lines must be a positive integer")
    try:
        lines = IMPLEMENTATIONS[args.impl](args.file, args.lines)
    except OSError as exc:
        raise SystemExit(f"pytail: {exc}") from None
    print("\n".join(lines))


if __name__ == "__main__":
    main()
