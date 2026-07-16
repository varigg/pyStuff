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

## pyecho

Two echo servers over raw sockets: a sequential one that serves a single
client at a time, and a threaded one that overrides only the dispatch step
to hand each connection its own handler thread. An interactive line client
talks to either. The integration tests bind an ephemeral port and exercise
a live server — including two concurrent clients against the threaded
variant, which the sequential one would queue.

```console
$ uv run python pyecho/echo.py --threaded --port 9999
$ uv run python pyecho/client.py --port 9999
> hello
hello
> exit
```

## stockprice

A stock price tracker that accepts out-of-order updates and corrections
while keeping every operation fast: a dict is the source of truth, and twin
heaps answer `maximum()`/`minimum()` with **lazy deletion** of entries that
corrections have invalidated. Update is O(log n), current is O(1), and the
extremes are O(log n) amortized. The tests include a randomized comparison
against a naive model.

## trainschedule

Reachability in a train timetable where the position in each train's stop
list is the time it calls there. Since a connection only exists if the
train hasn't already left, the solution is a breadth-first search over
**(station, arrival time) states** — a time-expanded graph — rather than
over stations. The tests focus on connections that timing breaks.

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
