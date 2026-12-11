"""Arrow-key prompts for `agentkit init`: a radio list for choices and a Yes/No toggle.

Standard library only. Unix terminals use termios; Windows uses msvcrt. Everything else (piped input, CI,
TERM=dumb, AGENTKIT_PLAIN=1) falls back to the plain numbered prompts in agentkit_init.
"""
from __future__ import annotations

import os
import shutil
import sys

UP, DOWN, LEFT, RIGHT, ENTER, CANCEL = "up", "down", "left", "right", "enter", "cancel"


def supported() -> bool:
    if os.environ.get("AGENTKIT_PLAIN") or os.environ.get("TERM") == "dumb":
        return False
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return False
    if os.name == "nt":
        try:
            import msvcrt  # noqa: F401
            _enable_windows_ansi()
            return True
        except ImportError:
            return False
    try:
        import termios  # noqa: F401
        import tty  # noqa: F401
        return True
    except ImportError:
        return False


def _enable_windows_ansi() -> None:
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
    except Exception:
        pass


# ------------------------------------------------------------------ colours
_COLOR = not os.environ.get("NO_COLOR")


def _c(code: str, s: str) -> str:
    return f"\x1b[{code}m{s}\x1b[0m" if _COLOR else s


def accent(s: str) -> str:
    return _c("36;1", s)      # bold cyan


def dim(s: str) -> str:
    return _c("2", s)


def bold(s: str) -> str:
    return _c("1", s)


# ------------------------------------------------------------------ key reading
def _keys_unix():
    """Yield keys until the caller stops; terminal is in cbreak mode meanwhile."""
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        while True:
            data = os.read(fd, 64).decode("utf-8", "replace")
            i = 0
            keys = []
            while i < len(data):
                ch = data[i]
                if ch == "\x1b":
                    seq = data[i:i + 3]
                    if seq in ("\x1b[A", "\x1bOA"):
                        keys.append(UP); i += 3; continue
                    if seq in ("\x1b[B", "\x1bOB"):
                        keys.append(DOWN); i += 3; continue
                    if seq in ("\x1b[C", "\x1bOC"):
                        keys.append(RIGHT); i += 3; continue
                    if seq in ("\x1b[D", "\x1bOD"):
                        keys.append(LEFT); i += 3; continue
                    keys.append(CANCEL if len(data) == 1 else None); i += 1; continue
                if ch in ("\r", "\n"):
                    keys.append(ENTER)
                elif ch == "\x03":
                    keys.append(CANCEL)
                elif ch == "\x04":
                    keys.append(CANCEL)
                else:
                    keys.append(ch)
                i += 1
            stop = yield keys
            if stop:
                return
    finally:
        termios.tcflush(fd, termios.TCIFLUSH)   # drop keys typed ahead (e.g. the Enter after "y")
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def _keys_windows():
    import msvcrt
    while True:
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            code = msvcrt.getwch()
            key = {"H": UP, "P": DOWN, "M": RIGHT, "K": LEFT}.get(code)
        elif ch == "\r":
            key = ENTER
        elif ch in ("\x03", "\x1b"):
            key = CANCEL
        else:
            key = ch
        stop = yield [key]
        if stop:
            while msvcrt.kbhit():
                msvcrt.getwch()
            return


def _key_stream():
    return _keys_windows() if os.name == "nt" else _keys_unix()


# ------------------------------------------------------------------ drawing
def _width() -> int:
    return max(20, shutil.get_terminal_size((80, 24)).columns - 1)


def _fit(s: str, plain_len: int, width: int) -> str:
    """Truncate a line so it never wraps (wrapping breaks the redraw)."""
    return s if plain_len <= width else s[: max(0, len(s) - (plain_len - width) - 1)] + "…"


def _write(s: str) -> None:
    sys.stdout.write(s)
    sys.stdout.flush()


def _finish(question: str, answer: str, lines_drawn: int) -> None:
    # move to the question line, clear the block, print the one-line summary
    _write(f"\r\x1b[{lines_drawn}A")       # cursor sits on the line below the block
    _write("\x1b[J")
    _write(f"{accent('?')} {question} {accent(answer)}\n\x1b[?25h")


# ------------------------------------------------------------------ radio list
def select(question: str, options: list[tuple[str, str]], default: str, hint: str = "↑/↓ to move, Enter to choose") -> str:
    """Vertical radio list. options = [(value, label)]. Returns the chosen value."""
    values = [v for v, _ in options]
    idx = values.index(default) if default in values else 0
    width = _width()

    def draw(first: bool) -> int:
        if not first:
            _write(f"\r\x1b[{len(options)}A")
        lines = [f"{accent('?')} {bold(question)}  {dim(hint)}"] if first else []
        for i, (_, label) in enumerate(options):
            mark = accent("◉") if i == idx else dim("○")
            text = accent(label) if i == idx else label
            prefix = accent("❯") if i == idx else " "
            line = f"{prefix} {mark} {text}"
            lines.append(_fit(line, len(label) + 4, width))
        if first:
            _write("\x1b[?25l" + "\n".join(lines) + "\n")
        else:
            for line in lines:
                _write("\r\x1b[2K" + line + "\n")
        return len(options) + 1

    drawn = draw(True)
    keys = _key_stream()
    batch = next(keys)
    try:
        while True:
            for k in batch:
                if k == CANCEL:
                    _write("\x1b[?25h\n")
                    raise KeyboardInterrupt
                if k in (UP, "k"):
                    idx = (idx - 1) % len(options)
                elif k in (DOWN, "j", "\t"):
                    idx = (idx + 1) % len(options)
                elif k == ENTER:
                    _finish(question, options[idx][1].split("  (")[0].split(" — ")[0].strip(), drawn + 0)
                    return values[idx]
                elif isinstance(k, str) and k.isdigit() and 1 <= int(k) <= len(options):
                    idx = int(k) - 1
                    draw(False)
                    _finish(question, options[idx][1].split("  (")[0].split(" — ")[0].strip(), drawn)
                    return values[idx]
            draw(False)
            batch = keys.send(False)
    finally:
        try:
            keys.send(True)
        except StopIteration:
            pass


# ------------------------------------------------------------------ yes / no toggle
def confirm(question: str, default: bool = True) -> bool:
    """Horizontal Yes / No toggle. ←/→ (or ↑/↓, Tab) switch, Enter confirms, y/n answer directly."""
    choice = default
    width = _width()

    def line() -> str:
        yes = f"{accent('◉ Yes')}" if choice else f"{dim('○')} Yes"
        no = f"{accent('◉ No')}" if not choice else f"{dim('○')} No"
        s = f"{accent('?')} {bold(question)}  {yes}   {no}  {dim('←/→, Enter')}"
        return _fit(s, len(question) + 30, width)

    _write("\x1b[?25l" + line())
    keys = _key_stream()
    batch = next(keys)
    try:
        while True:
            for k in batch:
                if k == CANCEL:
                    _write("\x1b[?25h\n")
                    raise KeyboardInterrupt
                if k in (LEFT, RIGHT, UP, DOWN, "\t", "h", "l"):
                    choice = not choice
                elif k == ENTER:
                    _write("\r\x1b[2K" + f"{accent('?')} {question} {accent('Yes' if choice else 'No')}\n\x1b[?25h")
                    return choice
                elif isinstance(k, str) and k.lower() in ("y", "n"):
                    choice = k.lower() == "y"
                    _write("\r\x1b[2K" + f"{accent('?')} {question} {accent('Yes' if choice else 'No')}\n\x1b[?25h")
                    return choice
            _write("\r\x1b[2K" + line())
            batch = keys.send(False)
    finally:
        try:
            keys.send(True)
        except StopIteration:
            pass
