#!/usr/bin/env bash
# check: bash
set -euo pipefail
cd "$(mktemp -d)"

# @@ data
cat > access.log <<'LOG'
10.0.0.1 10:00:01 GET /cart 200 12
10.0.0.2 10:00:01 GET /cart 200 15
10.0.0.1 10:00:02 POST /pay 500 230
10.0.0.3 10:00:02 GET /cart 200 11
10.0.0.1 10:00:03 GET /home 200 8
10.0.0.2 10:00:03 POST /pay 504 3000
10.0.0.1 10:01:00 GET /cart 404 5
10.0.0.4 10:01:01 POST /pay 200 180
LOG
# @@ ask
# Who sends the most requests?
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -2
# = 4 10.0.0.1
# = 2 10.0.0.2

# Server errors per path
awk '$5 >= 500 {n[$4]++} END {for (p in n) print p, n[p]}' access.log
# = /pay 2

# Error rate
awk '$5 >= 500 {bad++} END {printf "%.1f %%\n", 100 * bad / NR}' access.log
# = 25.0 %

# Average time per path, slowest first
awk '{sum[$4] += $6; n[$4]++} END {for (p in n) printf "%s %.0f\n", p, sum[p] / n[p]}' access.log | sort -k2 -rn
# = /pay 1137
# = /cart 11
# = /home 8

# 95th percentile: sort, then take the line at 95 per cent
awk '{print $6}' access.log | sort -n | awk '{v[NR] = $1} END {i = NR * 0.95; if (i > int(i)) i = int(i) + 1; print v[i]}'
# = 3000

# Requests per minute
cut -d' ' -f2 access.log | cut -c1-5 | sort | uniq -c
# = 6 10:00
# = 2 10:01

# Lines around the first error
grep -n -m1 -B1 ' 500 ' access.log
# = 2-10.0.0.2 10:00:01 GET /cart 200 15
# = 3:10.0.0.1 10:00:02 POST /pay 500 230

# @@ files
mkdir -p conf old
echo 'host=old.example.com port=80' > "conf/my shop.conf"
echo 'host=old.example.com port=81' > conf/api.conf

find . -name '*.conf' -size -10k | sort
# = ./conf/api.conf
# = ./conf/my shop.conf

# Replace in all files, safe for names with spaces
find conf -name '*.conf' -print0 | xargs -0 sed -i 's/old\.example/new.example/'
grep -rh host conf | sort
# = host=new.example.com port=80
# = host=new.example.com port=81

# What is in one list and not in the other?
printf '%s\n' a b c > want; printf '%s\n' b c d > have
comm -23 want have
# = a

# Pack and look inside
tar -czf conf.tar.gz conf && tar -tzf conf.tar.gz | grep -c conf$
# = 2
# @@ end
