#!/bin/bash
# Every short test, eight at a time. Usage: test/quick.sh [OUTDIR]      (set PYTHON to a Python that has PyBoy; with SAMEBOY_LIB and SAMEBOY_BOOT set, some run on both emulators)
cd "$(dirname "$0")/.."; O="${1:-build/quick}"; mkdir -p "$O"; export O PY="${PYTHON:-python3}"
{ echo "lint tools/lint.py"; echo "clumsy tools/prove.py clumsy"; echo "reach tools/reach.py"; echo "no test/no.py $O/no.png"; echo "menus test/menus.py $O/menus"; echo "death test/death.py $O/death.png"; echo "autosave test/autosave.py $O/autosave.png"
  echo "aftertalk test/aftertalk.py"; echo "afterboss test/afterboss.py"; for n in 1 2 3 4 5 6 7 8 9; do echo "fight$n test/fight.py $n"; done
  for t in $(ls test/x_*.py 2>/dev/null | grep -v 'x_chalk\|x_rings'); do b=$(basename "$t" .py); echo "${b#x_} $t"; done
  if [ -n "$SAMEBOY_LIB" ]; then echo "no_hw test/no.py sameboy $O/no_hw.png"; echo "stack test/stack.py"; echo "menus_hw test/menus.py $O/menus_hw sameboy"; echo "death_hw test/death.py $O/death_hw.png sameboy"; for q in r d cn; do echo "speed_$q test/speed.py maps $q"; done; echo "speedboss test/speed.py boss"; echo "night_hw test/x_night.py 8 sameboy"; echo "small_hw test/x_small.py sameboy"; echo "again_hw test/x_again.py sameboy"; echo "first_hw test/x_first.py sameboy"; echo "way_hw test/x_way.py sameboy"; echo "fly_hw test/x_fly.py 1 4 sameboy"; echo "air_hw test/x_air.py sameboy 1 5"; echo "kick_hw test/x_kick.py sameboy"; echo "coins_hw test/x_coins.py sameboy"; echo "odds_hw test/x_odds.py sameboy $O/odds_hw.png"; echo "hats_hw test/x_hats.py sameboy"; for q in 0 1 2; do echo "rings_hw$q test/x_rings.py $q/3 sameboy"; done; fi
  for q in 0 1 2 3; do echo "rings$q test/x_rings.py $q/4"; done
  for q in "1 2 3" "4 5 6" "7 8 9"; do echo "chalk${q%% *} test/x_chalk.py $q"; done
  for q in "10 11 12 13 14 15 16 17 18" "19 20 21 22 23 24 25 26 27" "28 29 30 31 32 33 34 35 36"; do echo "odds${q%% *} test/x_odds.py $q"; done
} | xargs -P 8 -L 1 bash -c 'n=$0; "$PY" "$@" > "$O/$n.txt" 2>&1; r=$?; if [ $r != 0 ] || grep -qE "FAIL|LOST|DIED|TIME UP|Traceback" "$O/$n.txt"; then echo "FAIL $n  ($O/$n.txt)"; else echo "ok   $n: $(tail -1 "$O/$n.txt" | cut -c1-110)"; fi'
