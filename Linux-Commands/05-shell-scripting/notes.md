---
title: Shell scripting for test work
priority: 1
jd: Bash / shell scripting, Linux / Unix, CI/CD
---
## Keywords to say
`set -euo pipefail` · quote every variable · `"$@"` · exit codes · `trap … EXIT` cleans up · `[[ ]]` · `$(…)` · `xargs -P` or `&` and `wait` · idempotent · ShellCheck · above about 100 lines: Python

## 30-second answer
I start scripts with **`set -euo pipefail`**: stop at errors, at unknown variables and at errors inside a pipe. I put **quotes around every variable**, clean up temporary files with **`trap … EXIT`**, and return a correct **exit code**, as the pipeline only looks at that. A good script is **idempotent**: a second run does no harm. ShellCheck runs in the pipeline. If the script needs data structures, JSON logic or more than about a hundred lines, I write it in Python.

## Learn
### A small regression runner
Runs all tests in parallel, compares each output with a saved result, and reports by exit code.

{{code: runner.sh#runner}}

### Why quotes and pipefail
{{code: runner.sh#basics}}

### Clean up, wait, try again
{{code: runner.sh#patterns}}

### Signs to know
| Sign | Meaning |
|---|---|
| `$?` | exit code of the last command |
| `$#`, `"$@"` | number of arguments, all arguments, each intact |
| `$$`, `$!` | own process ID, ID of the last background process |
| `${x:-default}` | value, or default if empty |
| `${x:?message}` | stop if empty |
| `${file##*/}`, `${file%.*}` | file name without folder, without ending |

## Interview questions
### What does `set -euo pipefail` do?
`-e`: ends at a failing command. `-u`: an unknown variable is an error. `pipefail`: a pipe fails if **any** part fails, not only the last. Exceptions: in `if`, `&&`, `||` the `-e` does not apply.

### How do exit codes work, and how should a test runner report?
0 is success, everything else an error, 0 to 255. The runner returns non-zero if any test fails, and different codes for "tests failed" and "could not run at all". pytest: 1 and 2 to 5.

### `$*` or `$@`?
Use `"$@"`: each argument stays one argument, even with spaces. `"$*"` makes one string of all.

### `[ ]` or `[[ ]]`?
`[[ ]]` belongs to bash: safer with empty variables, patterns and `=~`. `[ ]` works in every `sh`.

### How do you run commands in parallel and collect the results?
`xargs -P 4`, or `cmd & pids+=($!)` and then `wait "$pid"` for **each** ID, because only this gives its exit code.

### How do you make a script idempotent?
Check before you change: `mkdir -p`, `ln -sfn`, `grep -q … || echo … >> file`. Write to a temporary file and then `mv`, which is atomic on the same file system.

### How do you debug a script?
`bash -x script`, `PS4='+$LINENO: '`, `bash -n` for the syntax only, ShellCheck.

### How do you run something on many machines?
`ssh host 'bash -s' < script.sh` for a few, with key and timeout. For many: Ansible. Collect output and exit code per host.

### Bash or PowerShell?
Bash passes **text**, PowerShell **objects** with properties: `Get-Process | Where-Object CPU -gt 10`. So there no text needs to be taken apart. PowerShell also runs on Linux.

### When does a script become a Python program?
With nested data, JSON, HTTP with retries, real error handling, unit tests, or several authors.

### How do you pass secrets?
By environment variable or file with tight permissions, not as an argument, as `ps` shows arguments to everyone. Switch off `set -x` around it.

## Traps
- `for f in $(ls)`: breaks with spaces. Use `for f in *`.
- `cd "$dir"` without a check, followed by `rm`.
- `local x=$(false)` hides the error. First `local x`, then `x=$(…)`.
- A script written on Windows with CRLF line ends: `bad interpreter`.

## Lead angle
Scripts in the pipeline are production code: in Git, reviewed, with ShellCheck. The oldest unreviewed script is usually the one that breaks the release.
