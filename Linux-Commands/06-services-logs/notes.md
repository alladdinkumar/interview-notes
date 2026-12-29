---
title: Services, logs, permissions and start-up
priority: 2
jd: Linux / Unix, Monitoring / observability, OS / kernel internals
---
## Keywords to say
systemd unit · `systemctl status`, `journalctl -u … -f` · `Restart=on-failure` · timer or cron · logrotate · least privilege, sudo · umask, sticky bit, setuid · boot: firmware, bootloader, kernel, initramfs, systemd · `dmesg` · packages: apt, dnf

## 30-second answer
On most systems **systemd** starts and watches services. `systemctl status shop` shows state and the last messages, `journalctl -u shop --since "10 min ago"` the full log. If a service does not start, I read the message, start its command by hand **as the same user**, and check permissions, port, environment variables and missing files. The boot process goes: firmware, bootloader, kernel with initramfs, systemd, services, login. To find where it stops I look for the last message on the console.

## Learn
### A service
```ini
[Unit]
Description=Practice shop
After=network-online.target

[Service]
User=shop
ExecStart=/opt/shop/bin/server --port 8000
Restart=on-failure
RestartSec=5
TimeoutStopSec=30
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```
After a change: `systemctl daemon-reload && systemctl restart shop`. At boot: `systemctl enable shop`.

### Permissions and links
{{code: permissions.sh#permissions}}

### From power-on to login
| Step | What happens | If it stops here |
|---|---|---|
| Firmware (UEFI) | tests hardware, finds the boot disk | no boot device, Secure Boot |
| Bootloader (GRUB) | loads kernel and initramfs | `grub>` prompt |
| Kernel | starts drivers, mounts initramfs | panic, no output |
| Initramfs | loads disk drivers, mounts the real root | `unable to mount root fs`, emergency shell |
| systemd | starts services in parallel | service failed: `systemctl --failed` |
| Login | network, SSH | reachable by console only |

## Interview questions
### A service does not start. What do you do?
`systemctl status`, `journalctl -u name -b`, exit code. Then run the command as the service user. Frequent causes: wrong right or owner, port in use, missing variable, wrong path, SELinux (`ausearch -m avc`).

### How do you search in the journal?
`journalctl -u shop --since today -p err`, `-f` to follow, `-b -1` for the **previous** boot, `-k` for the kernel, `-o json` for tools.

### cron or systemd timer?
Cron is simple and everywhere: `*/5 * * * * cmd`. Timers have logs, dependencies and can catch up on missed runs. Classic error with cron: other `PATH` and environment than in your shell.

### Two cron runs overlap. How do you prevent it?
`flock -n /tmp/job.lock command`.

### What does logrotate do?
Renames, compresses and deletes old logs. The program must reopen its file, or `copytruncate` is used. Otherwise it writes into the renamed or deleted file.

### What are setuid and the sticky bit?
Setuid: the program runs with the rights of its **owner**, for example `passwd`. Security tests search for such files: `find / -perm -4000`. Sticky bit on `/tmp`: only the owner may delete a file.

### What does the initramfs do?
A small file system in memory, with the drivers needed to reach the real root disk. If one is missing after a kernel update, the boot stops. Rebuild it with `update-initramfs` or `dracut`.

### Which kernel parameters help with a boot problem?
`console=ttyS0,115200` for serial output, `nomodeset` for graphics, `systemd.unit=rescue.target`, `init=/bin/bash`, remove `quiet`, and `panic=10` for automatic restart in the lab.

### How do you find the reason for a restart in the night?
`last -x reboot`, `journalctl -b -1 -e`, `dmesg` or kdump for a panic, the event log of the management controller (BMC) for power and temperature.

### A performance regression appeared between two kernel versions. How do you find the commit?
`git bisect` with a script that builds, boots (or `kexec`, which skips the firmware) and measures. With noise, repeat each step until clearly good or bad. Boot failure: exit code 125 to skip.

### What does Secure Boot do?
The firmware starts only signed bootloaders, these only signed kernels, and these only signed modules. Own test modules therefore need a signed key or a machine without it.

## Traps
- `chmod 777` as the solution.
- Reading only today's log, though the restart was yesterday.
- Changing the unit file without `daemon-reload`.

## Lead angle
For each new service I add four tests: starts after reboot, restarts after a crash, stops cleanly in time, logs rotate without loss. They take an hour and prevent the typical calls at night.
