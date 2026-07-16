# pyStuff

Small Python command line tools and experiments, kept as a learning showcase.
The tools themselves use only the standard library; the project is managed
with [uv](https://docs.astral.sh/uv/) (Python 3.12, pytest as a dev
dependency for the examples in `pytest/`). Run `uv sync` once after cloning.

## pytail

Three implementations of `tail -n`, from naive to seek-based:

- **deque** — read the file forwards, keeping only the last N lines in a
  bounded `collections.deque` (O(window) memory, but reads the whole file).
- **buffer** — seek backwards from the end of the file in fixed-size chunks
  until enough newlines have been collected.
- **doubling** — re-read an end-relative span that doubles in size until it
  contains enough newlines.

```console
$ uv run python pytail/pytail.py -n 5 pytail/test.log
$ uv run python pytail/pytail.py -n 5 --impl buffer pytail/test.log
```

All three implementations are tested against a common reference across edge
cases (empty files, missing trailing newlines, CRLF endings, files larger
than the read buffer): `uv run pytest`.

## pyshell

A minimal interactive shell built directly on the `fork`/`exec`/`waitpid`
syscalls, to understand how a real shell launches processes. Supports the
`cd` and `exit` builtins; everything else is forked and exec'd.

```console
$ uv run python pyshell/psh.py
> ls -l
> cd /tmp
> exit
```

## pytest

Notes and examples on configuring pytest output and logging: how captured
stdout/stderr, the `logging` module, and traceback verbosity interact, and
how to configure concise-by-default output that can be dialed up when
diagnosing failures. Start with [the tutorial](pytest/README.md); the test files are
deliberately failing examples that demonstrate the different output channels
(`my.xml` is the JUnit XML those runs produce).

```console
$ cd pytest && uv run pytest
```
