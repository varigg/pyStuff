# Logging in PyTest

**TL;DR:** In your `pytest.ini` file use the following options:

```ini
addopts = --show-capture=no --tb=no
```

Make sure to remove `-s` if it is present.
This will create a terminal output that only has the results and failure
reason and avoids detailed and often confusing logging output.
If there are test failures and the root cause cannot be determined from the
error information, rerun the failing test using command line parameters such
as `--show-capture=yes` (or `-s`) and `--tb=long` to get more detailed output.

## Introduction

When executing tests, it's crucial to consider the balance between concise
and detailed output, as these requirements often conflict depending on the
test run's purpose. For instance, in a production deployment verification
(PDV) pipeline, the primary goal is to obtain test results swiftly, making
concise output beneficial for quickly identifying which tests have failed.
Conversely, when diagnosing a test failure, a more verbose output is
necessary to gather comprehensive information for troubleshooting.

My recommendation is to configure the default behavior with the assumption
that all tests will pass. This approach aligns with the ultimate goal of test
success. Therefore, by default, test output should be succinct, providing a
clear overview of the test results. However, if tests fail and the cause of
failure is not immediately apparent, it's advisable to use configuration
parameters that generate more detailed output. This strategy ensures that the
test output is tailored to the specific needs of the test run, optimizing
both the efficiency of the testing process and the ease of diagnosing issues.

PyTest allows configuration both through the `pytest.ini` (or
`pyproject.toml`) file and the command line, with command line options
overriding options specified in the config file. Considering the above
strategy, test projects should be configured through their `pytest.ini` to
provide minimal output, that can be increased through more verbose command
line options when analyzing test failures.

## Test Output

Given the following test:

```python
import sys
import logging

def test_fail():
    print("some information about the test")
    print("context for error", file=sys.stderr)
    logging.error("logging the error")
    assert 3 == 5
def test_success():
    print("more output")
    assert 5 == 5
```

the default terminal output of a pytest test session looks like this:

```console
================================================= test session starts ==================================================
platform linux -- Python 3.8.0, pytest-8.1.1, pluggy-1.4.0
rootdir: /home/varigg/projects/pyStuff/pytest
collected 2 items

test2.py F.                                                                                                      [100%]

======================================================= FAILURES =======================================================
______________________________________________________ test_fail _______________________________________________________

    def test_fail():
        print("some information about the test")
        print("context for error", file=sys.stderr)
        logging.error("logging the error")
>       assert 3 == 5
E       assert 3 == 5

test2.py:8: AssertionError
------------------------------------------------- Captured stdout call -------------------------------------------------
some information about the test
------------------------------------------------- Captured stderr call -------------------------------------------------
context for error
-------------------------------------------------- Captured log call ---------------------------------------------------
ERROR    root:test2.py:7 logging the error
=============================================== short test summary info ================================================
FAILED test2.py::test_fail - assert 3 == 5
============================================= 1 failed, 1 passed in 0.01s ==============================================
```

- **Test Session Start**: At the beginning of the test run, pytest displays
  information about the test session, including the platform, Python version,
  pytest version, and the root directory of the project. This section sets
  the context for the test run.
- **Test Collection**: After the test session starts, pytest collects all the
  tests to be run. It displays the number of tests collected, which helps in
  understanding the scope of the test run.
- **Test Execution**: As tests are executed, pytest provides a progress
  indicator for each test. A dot (`.`) represents a passed test, an `F`
  indicates a failed test, and an `E` signifies an error during the test
  execution. This real-time feedback helps in quickly identifying which tests
  have passed or failed.
- **Detailed Failure Information**: For any tests that fail or encounter
  errors, pytest provides detailed information about the failure. This
  includes the test function or method name, the line of code where the
  failure occurred, and the type of error or assertion that failed. This
  section is important for diagnosing and fixing test failures.
- **Captured Output**: Covered in its own section below.
- **Short Test Summary**: After all tests have been executed, pytest provides
  a short summary of the test results, including the number of failed and
  passed tests. This summary gives a quick overview of the test run's
  outcome.
- **Detailed Summary Report**: Optionally, pytest can produce a detailed
  summary report that includes more information about the test run, such as
  the duration of each test and the overall test session. This report is
  useful for analyzing test performance and identifying areas for
  optimization.

## Captured Output

By default, pytest captures all output (stdout and stderr) to keep the test
results clean and focused, making it easier to read test results and errors.
This behavior is particularly useful for preventing test output from
cluttering the console, especially when tests contain extensive logging
statements. The output is shown in a separate section above the summary info,
but can be disabled with the `--show-capture=no` flag.

Example:

```python
def test_fail():
    print("debugging statement that could be helpful")
    print("context for error", file=sys.stderr)
    assert 3 == 5
```

With `--show-capture=no`, the failure report contains only the traceback and
the assertion; both print statements are suppressed until you rerun with
`--show-capture=yes` (or `-s`) to see them.
