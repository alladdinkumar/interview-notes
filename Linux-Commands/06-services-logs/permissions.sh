#!/usr/bin/env bash
# check: linux
cd "$(mktemp -d)"

# @@ permissions
umask 027                               # taken away from new files: 666 - 027, folders 777 - 027
touch report; mkdir results
stat -c '%a %A %n' report results
# = 640 -rw-r----- report
# = 750 drwxr-x--- results

chmod u=rwx,g=rx,o= report; stat -c '%a' report
# = 750
stat -c '%a' /tmp                       # 1 = sticky bit
# = 1777

# Two kinds of link
echo data > original
ln original hard; ln -s original soft
stat -c '%h names' original
# = 2 names
rm original
cat hard                                # same inode: the data is still there
# = data
cat soft 2>/dev/null || echo "broken link"
# = broken link

# Only one run at a time
flock -n lock sleep 1 &
sleep 0.2
flock -n lock echo "I run" || echo "another run is active"
# = another run is active
# @@ end
