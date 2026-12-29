#!/usr/bin/env bash
# check: bash
cd "$(mktemp -d)"
mkdir tests expected
echo 'echo 42' > tests/answer.sh;                 echo 42 > expected/answer
echo 'echo "two words"' > "tests/with space.sh";  echo "two words" > "expected/with space"
echo 'echo 7' > tests/broken.sh;                  echo 8 > expected/broken

# @@ runner
set -euo pipefail

run_one() {
  local file=$1 name
  name=$(basename "$file" .sh)
  if timeout 5 bash "$file" > "$name.out" 2>&1 && diff -u "expected/$name" "$name.out" > "$name.diff"; then
    echo "PASS $name"
  else
    echo "FAIL $name"
    return 1
  fi
}
export -f run_one

status=0
find tests -name '*.sh' -print0 | xargs -0 -P 4 -I{} bash -c 'run_one "$1"' _ {} > results || status=1
sort results
echo "exit code for the pipeline: $status"
# = FAIL broken
# = PASS answer
# = PASS with space
# = exit code for the pipeline: 1

tail -2 broken.diff
# = -8
# = +7

# @@ basics
count() { echo $#; }
args=("two words" three)
count ${args[@]}                    # without quotes the shell splits at spaces
# = 3
count "${args[@]}"
# = 2

(set +o pipefail; false | true && echo "error not noticed")
# = error not noticed
false | true || echo "error noticed"
# = error noticed

file=/var/log/shop/app.log.gz
echo "${file##*/} ${file%/*} ${file%.*} ${missing:-nothing}"
# = app.log.gz /var/log/shop /var/log/shop/app.log nothing

# @@ patterns
retry() {                           # retry 5 command: waits longer each time
  local tries=$1 pause=0.05; shift
  until "$@"; do
    ((--tries > 0)) || return 1
    sleep $pause; pause=$(awk "BEGIN {print $pause * 2}")
  done
}
attempt() { echo x >> calls; (($(wc -l < calls) >= 3)); }       # works at the third call
retry 5 attempt && echo "worked after $(wc -l < calls | tr -d ' ') calls"
# = worked after 3 calls

cat > job.sh <<'END'
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"; echo "cleaned up"' EXIT       # also after an error
echo "working"
false                                               # the script ends here
echo "never reached"
END
bash job.sh || echo "failed with exit code $?"
# = working
# = cleaned up
# = failed with exit code 1
# @@ end
