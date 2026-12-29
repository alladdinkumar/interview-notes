---
title: Files and text
priority: 1
jd: Linux / Unix, Bash / shell scripting
---
## Keywords to say
pipe: small tools in a row · `grep`, `sed`, `awk` · `sort | uniq -c | sort -rn` · `find … -exec` or `xargs -0` · inode, hard link, soft link · `rwx`, 755, 644, umask · `df` blocks, `du` files · `less`, `tail -F` · exit code 1 of `grep` = nothing found

## 30-second answer
Linux gives small tools that read text and pass it on through **pipes**. For logs I use `grep` to select, `awk` for columns and sums, `sort | uniq -c | sort -rn` for "top ten", and `sed` for replacing. `find` looks for files by name, age or size. So in one line I can say which address sends most requests, what the error rate is and where the 95th percentile lies, without loading the log into another tool. I also know files behind the name: **inode**, links, owner and permissions.

## Learn
### A log with six columns: address, time, method, path, status, milliseconds
{{code: logs.sh#data}}

### Questions to a log, answered in one line
{{code: logs.sh#ask}}

### Find and change files
{{code: logs.sh#files}}

### Permissions
| Number | Letters | Usual for |
|---|---|---|
| 755 | `rwxr-xr-x` | programs, folders |
| 644 | `rw-r--r--` | files |
| 600 | `rw-------` | private keys |
| 1777 | `rwxrwxrwt` | `/tmp`: only the owner may delete a file (sticky bit) |

For a folder, `x` means "may enter", `r` "may list", `w` "may create and delete inside".

## Interview questions
### How do you find the ten most frequent errors in a log?
`grep ERROR app.log | sed 's/[0-9]\+/N/g' | sort | uniq -c | sort -rn | head`. The `sed` replaces numbers, so that equal errors with different IDs are counted together.

### What is the difference between a hard link and a soft link?
A hard link is a second name for the same **inode**: same data, only in the same file system, and the data stays until the last name is gone. A soft link is a small file with a **path**: works across file systems and for folders, but breaks when the target is moved.

### What is an inode?
The record of a file: type, owner, rights, times, size, places of the data. The name is not in it but in the folder. A disk can run out of inodes although space is free: `df -i`.

### `find` or `grep -r`?
`find` searches by properties: name, size, age, owner. `grep -r` searches in the contents. Together: `find . -name '*.log' -mtime -1 -print0 | xargs -0 grep -l timeout`.

### Why `-print0` and `xargs -0`?
Names may contain spaces and line breaks. With a zero byte as separator nothing is torn apart.

### `>` , `>>`, `2>&1`, `| tee`?
`>` overwrites, `>>` appends, `2>&1` sends errors to the same place as output, `tee` writes to a file **and** the screen. Order matters: `cmd > file 2>&1`.

### `tail -f` or `tail -F`?
`-F` follows the **name** and continues after log rotation. `-f` stays with the old file.

### How do you look at a 20 GB log?
`less` (does not load it all), `tail -n 1000`, `grep -m 20`, `sed -n '1000,1100p;1100q'`, `zgrep` for compressed files. Do not open it in an editor.

### How do you compare two outputs?
`diff -u a b`, for sorted lists `comm -3`, for JSON first `jq -S .` on both.

### What do 755 and `chmod u+x` mean?
Three digits for owner, group, others, each the sum of read 4, write 2, execute 1. `u+x` only adds the execute right for the owner.

### `cp`, `rsync` or `scp`?
`rsync -av --delete` copies only differences and can continue. `scp` copies everything via SSH. With `rsync` try `--dry-run` first, since `--delete` removes files at the target.

## Traps
- `sort file > file` empties the file, since the shell opens it first. Use `sort -o file file`.
- `uniq` only merges **neighbours**: sort before.
- `grep` in a script with `set -e`: no match ends the script.
- `rm -rf $DIR/*` with an empty variable. Write `"${DIR:?}"/`.

## Lead angle
Interviewers often share a screen and give a log. Say the steps aloud: "first I look at the format with `head`, then I choose the column, then count". The thinking is worth more than the perfect option.
