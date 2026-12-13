# Windows-Specific Quirks

Hermes runs natively on Windows (PowerShell, cmd, Windows Terminal, git-bash
mintty, VS Code integrated terminal). Most of it just works, but a handful
of differences between Win32 and POSIX have bitten us — document new ones
here as you hit them so the next person (or the next session) doesn't
rediscover them from scratch.

### Input / Keybindings

**Alt+Enter doesn't insert a newline** — Windows Terminal (and mintty) grab it
for fullscreen before prompt_toolkit sees it. Use **Ctrl+Enter** instead (the
CLI binds it to newline on Windows; raw Ctrl+J does the same, harmlessly).
To inspect how your terminal reports a keystroke, run
`python scripts/keystroke_diagnostic.py` from the repo root.

### Config / Files

**HTTP 400 "No models provided" on first run** — `config.yaml` was saved with
a UTF-8 BOM (Notepad does this). Re-save as UTF-8 without BOM;
`hermes config edit` writes correctly.

### `execute_code` / Sandbox

**WinError 10106** from the sandbox child process — it can't create an
`AF_INET` socket. Root cause is usually Hermes's env scrubber dropping
`SYSTEMROOT`/`WINDIR`/`COMSPEC` (Python's `socket` needs `SYSTEMROOT` to find
`mswsock.dll`), not a broken Winsock LSP. The `_WINDOWS_ESSENTIAL_ENV_VARS`
allowlist in `tools/code_execution_env.py` covers it; if you still hit it,
echo `os.environ` inside an `execute_code` block to confirm `SYSTEMROOT` is set.

### Testing on Windows

Prepare the checkout through PM first. With its Python 3.14, build an independent
test environment at a fresh path:

```powershell
python -m pm.build_env --source . --out .venv --group dev --group test
```

The output must not exist. Before regeneration, stop its processes and explicitly
remove only that disposable environment. Do not install into the application
payload or modify a selected dependency generation.

Run the canonical runner through Git Bash:

```bash
scripts/run_tests.sh tests/foo/test_bar.py -v --tb=short
```

The runner discovers `.venv/Scripts/python.exe`, clears credentials and
`PYTHONPATH`, and isolates each test file. For an external test environment,
set `HERMES_PYTHON` to its Python executable. PM shell activation alone does
not supply pytest after the runner clears `PYTHONPATH`.

### Path / Filesystem

**Line endings.** Git may warn `LF will be replaced by CRLF`. Cosmetic — the
repo's `.gitattributes` normalizes. Don't let editors auto-convert committed
POSIX-newline files to CRLF.

**Forward slashes work almost everywhere.** `C:/Users/...` is accepted by
every Hermes tool and most Windows APIs. Prefer forward slashes in code
and logs — avoids shell-escaping backslashes in bash.

**Native tools get no path translation.** MSYS path conversion is off on this
host: invoke a native executable (`python`, `node`, `git`, `rg`) with `~/x` or
`/c/Users/x` and it receives that string verbatim — `can't open file
'C:\c\Users\...'`, `cannot change to`, `not found` — even though `cd`/`test`
(bash builtins) accept the same path happily. Pass `C:/Users/<name>/...`
(forward slashes, drive letter) to native programs; single-quote it, since a
backtick in the username breaks double-quoted shell paths.

**A backtick in the username silently eats bash double-quoted paths.** When
the profile dir contains a backtick (`C:\Users\nightmare``),
`"C:\Users\nightmare`\AppData\..."` opens command substitution: the rest of
the line is executed and you get `AppDataLocalPrograms...: command not found`
or `unexpected EOF while looking for matching`. Never interpolate such a path
inside double quotes — build it in Python from `os.environ["USERPROFILE"]`,
single-quote it, or use the escaped ``\` `` form. The same hazard applies to
paths passed into `powershell -Command` and to heredocs.

### Launching GUI apps (VS Code, editors) from the Hermes shell

`code --new-window <dir>` and `code <file>` from the Hermes bash tool often
exit 0 while no window appears — the CLI shim can't attach to the running
Electron instance from this non-interactive session. `cmd //c start`
mangles the quoted path, and `powershell -NoProfile -Command Start-Process
'C:\...'` mangles backslashes on the way through bash. The route that works:
write a tiny launcher and run it with the user's own Python.

```python
import os, subprocess, pathlib
home = pathlib.Path(os.environ["USERPROFILE"])
exe = home / "AppData/Local/Programs/Microsoft VS Code/Code.exe"
subprocess.Popen([str(exe), "--reuse-window", str(target)], close_fds=True)
```

`--reuse-window` opens the file in the existing window instead of spawning a
second one. Verify by window **title**, not process name:

```powershell
Get-Process Code | Where-Object {$_.MainWindowTitle -ne ''} | Select-Object -ExpandProperty MainWindowTitle
```

The title is `test.py - folder - Visual Studio Code`, which proves both the
window and the open file. Do not conclude the launch failed from
`tasklist | grep -i code` printing nothing — that MSYS pipe returns false
negatives while the app is running.

Same shape works for any Electron app on this host (Cursor, Windsurf,
Slack): Popen the `.exe` from Python, then confirm via `MainWindowTitle`.

