#!/usr/bin/env bash
# check: linux
cd "$(mktemp -d)"

# @@ signals
cat > worker.sh <<'END'
trap 'echo "finishing the last request"; exit 0' TERM
touch ready
while :; do sleep 0.1; done
END

bash worker.sh & pid=$!
until [[ -f ready ]]; do sleep 0.05; done
kill -TERM $pid                         # please stop
wait $pid; echo "exit code $?"
# = finishing the last request
# = exit code 0

rm ready; bash worker.sh & pid=$!
until [[ -f ready ]]; do sleep 0.05; done
kill -KILL $pid                         # cannot be caught: no cleanup
wait $pid; echo "exit code $?"
# = exit code 137

timeout 0.2 sleep 5; echo "exit code $?"
# = exit code 124

# @@ proc
sleep 30 & pid=$!
sleep 0.3                               # give it time to start
grep -E '^(Name|State|Threads)' /proc/$pid/status
# = Name: sleep
# = State: S (sleeping)
# = Threads: 1
renice -n 10 -p $pid > /dev/null
ps -o ni=,comm= -p $pid
# = 10 sleep
tr '\0' ' ' < /proc/$pid/cmdline; echo  # how was it started?
# = sleep 30
kill $pid

# A zombie: it has ended, but the parent has not asked for the exit code
python3 -c 'import os, time; os.fork() or os._exit(0); time.sleep(2)' & pid=$!
sleep 0.7
ps -o stat= --ppid $pid
# = Z*

# @@ deleted
head -c 5000000 /dev/zero > big.log
tail -f big.log > /dev/null & pid=$!    # some program has the file open
sleep 0.3
rm big.log                              # du no longer counts it, df still does
ls -l /proc/$pid/fd | grep deleted      # or: lsof +L1
# = * -> */big.log (deleted)
kill $pid                               # only now is the space free
# @@ end
