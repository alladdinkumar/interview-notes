#!/usr/bin/env bash
# check: linux
cd "$(mktemp -d)"; echo hello > index.html

# @@ listen
python3 -m http.server 8123 --bind 127.0.0.1 > /dev/null 2>&1 & pid=$!
until curl -s -o /dev/null http://127.0.0.1:8123/; do sleep 0.1; done

ss -ltnp 'sport = :8123' | tail -1              # who listens there?
# = LISTEN 0 * 127.0.0.1:8123 0.0.0.0:* users:*pid=*

curl -s -w 'status %{http_code}\n' http://127.0.0.1:8123/
# = hello
# = status 200
curl -s -o /dev/null http://127.0.0.1:8124/; echo "exit code $?"
# = exit code 7
# (7 = connection refused, 6 = name unknown, 28 = timed out)

# @@ timing
format='dns %{time_namelookup} connect %{time_connect} tls %{time_appconnect} first_byte %{time_starttransfer} total %{time_total}\n'
curl -s -o /dev/null -w "$format" http://127.0.0.1:8123/
# = dns 0.0* connect 0.0* tls 0.0* first_byte 0.* total 0.*
# @@ end
kill $pid
