"""Tests that all three tail implementations agree with a simple reference.

The interesting cases are the ones where the seek-based variants diverge
from a naive read: files larger than the read buffer, missing trailing
newlines, CRLF endings, and windows larger than the file.
"""

import subprocess
import sys
from pathlib import Path

import pytest
from pytail import IMPLEMENTATIONS

SCRIPT = Path(__file__).with_name("pytail.py")

CASES = {
    "empty": b"",
    "single-line": b"hello\n",
    "no-trailing-newline": b"first\nlast line has no newline",
    "crlf": b"one\r\ntwo\r\nthree\r\n",
    "blank-lines": b"a\n\n\nb\n\n",
    "larger-than-buffer": b"".join(b"line %d\n" % i for i in range(3000)),
}
WINDOWS = [1, 3, 25, 9999]


def reference(content: bytes, window: int) -> list[str]:
    return [line.decode() for line in content.splitlines()[-window:]]


@pytest.mark.parametrize("impl", IMPLEMENTATIONS.values(), ids=IMPLEMENTATIONS.keys())
@pytest.mark.parametrize("content", CASES.values(), ids=CASES.keys())
@pytest.mark.parametrize("window", WINDOWS)
def test_matches_reference(tmp_path, impl, content, window):
    source = tmp_path / "input.txt"
    source.write_bytes(content)
    assert impl(str(source), window) == reference(content, window)


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def test_cli_prints_last_lines(tmp_path):
    source = tmp_path / "input.txt"
    source.write_text("a\nb\nc\n")
    result = run_cli("-n", "2", str(source))
    assert result.returncode == 0
    assert result.stdout == "b\nc\n"


def test_cli_missing_file():
    result = run_cli("/no/such/file")
    assert result.returncode == 1
    assert result.stderr.startswith("pytail:")


def test_cli_rejects_nonpositive_window(tmp_path):
    source = tmp_path / "input.txt"
    source.write_text("a\n")
    result = run_cli("-n", "0", str(source))
    assert result.returncode == 2
