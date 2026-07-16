"""A minimal shell built directly on the fork/exec/waitpid syscalls."""

import os
import sys


def psh_exit(args: list[str]) -> int:
    print("Good Bye!")
    return 0


def psh_cd(args: list[str]) -> int:
    # bare `cd` goes home, like a real shell
    target = args[1] if len(args) > 1 else "~"
    try:
        os.chdir(os.path.expanduser(target))
    except OSError as exc:
        print(f"cd: {exc}", file=sys.stderr)
    else:
        print(os.getcwd())
    return 1


def psh_execute(args: list[str]) -> int:
    # ignore empty lines
    if not args:
        return 1

    # check if command is a builtin, i.e. cd and exit
    if args[0] in builtins:
        return builtins[args[0]](args)

    # fork the current process; the child gets pid 0
    pid = os.fork()
    if pid == 0:
        try:
            # execute the command in the child
            os.execvp(args[0], args)
        except OSError as exc:
            # exec failed: terminate the child immediately, otherwise a
            # second interpreter would fall back into the REPL loop
            print(f"psh: {args[0]}: {exc}", file=sys.stderr)
            os._exit(127)
    else:
        # parent waits until child exits or is killed
        while True:
            _, status = os.waitpid(pid, 0)
            if os.WIFSIGNALED(status) or os.WIFEXITED(status):
                break
    return 1


def psh_loop() -> None:
    status = 1
    while status:
        try:
            line = input("> ")
        except EOFError:
            # Ctrl-D ends the shell
            print()
            break
        except KeyboardInterrupt:
            # Ctrl-C abandons the current line and shows a fresh prompt
            print()
            continue
        status = psh_execute(line.split())


builtins = {"cd": psh_cd, "exit": psh_exit}

if __name__ == "__main__":
    psh_loop()
