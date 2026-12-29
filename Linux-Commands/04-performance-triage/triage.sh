#!/usr/bin/env bash
# check: linux

# @@ snapshot
snapshot() {
  echo "cores $(nproc) load $(cut -d' ' -f1-3 /proc/loadavg)"
  awk '/MemTotal|MemAvailable/ {printf "%s %d MB\n", $1, $2 / 1024}' /proc/meminfo
  [[ -r /proc/pressure/cpu ]] && sed -n '1s/^/cpu pressure: /p' /proc/pressure/cpu
  echo "waiting for the disk: $(ps -eo stat= | grep -c '^D')"
  echo "sockets: $(awk '/^TCP:/ {print "in use " $3 ", time_wait " $7}' /proc/net/sockstat)"
  ps -eo pcpu=,pid=,comm= --sort=-pcpu | head -1        # the busiest process
}

snapshot
# = cores * load *
# = MemTotal: * MB
# = MemAvailable: * MB
# = cpu pressure: some avg10=* avg60=* avg300=* total=*
# = waiting for the disk: *
# = sockets: in use *, time_wait *
# = *

# During a load test: one snapshot every five seconds until the test ends
# while kill -0 "$test_pid"; do date +%T; snapshot; sleep 5; done > "evidence-$(hostname).txt"
# @@ end
