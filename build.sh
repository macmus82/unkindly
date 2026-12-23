#!/bin/bash
# Builds UNKINDLY. Usage: ./build.sh [code|release]   ("code" skips the asset step)
set -e
cd "$(dirname "$0")"
GBDK_SRC="${GBDK_HOME:-$HOME/Library/Application Support/modretro-chromatic/toolchain/.local/gbdk}"
mkdir -p build/obj build/gen
ln -sfn "$GBDK_SRC" build/gbdk                      # lcc dislikes the space in "Application Support"
LCC=build/gbdk/bin/lcc
PY="${PYTHON:-python3}"
[ "$1" = code ] || "$PY" tools/gen.py                 # pictures, maps, words, music
N=1000; [ "$1" = release ] && { N=25000; rm -f build/obj/*.o; }      # release: slow, thorough optimiser
CF="-Wa-l -Wl-m -Wl-j -Isrc -Ibuild/gen -Wf--max-allocs-per-node$N -Wf--opt-code-speed"
pids=(); for f in src/*.c build/gen/*.c; do o=build/obj/$(basename "${f%.c}").o; b=$(basename "$f"); new=0
  if [ ! -f "$o" ] || [ "$f" -nt "$o" ]; then new=1; fi
  case "$b" in bank*) [ "${f%.c}.bin" -nt "$o" ] && new=1;; *) for h in src/*.h build/gen/res.h build/gen/names_snd.h; do [ "$h" -nt "$o" ] && new=1; done;; esac
  [ "$b" = sound.c ] && [ build/gen/music.h -nt "$o" ] && new=1; [ "$b" = boss.c ] && [ build/gen/bosspal.h -nt "$o" ] && new=1; [ "$b" = night.c ] && [ build/gen/night.h -nt "$o" ] && new=1; [ "$b" = way.c ] && [ build/gen/way.h -nt "$o" ] && new=1; [ "$b" = odd.c ] && [ build/gen/odd.h -nt "$o" ] && new=1; [ "$b" = fish.c ] && [ build/gen/fish.h -nt "$o" ] && new=1; [ "$b" = swap.c ] && [ build/gen/pets.h -nt "$o" ] && new=1; [ "$b" = menu.c ] && [ build/gen/text.h -nt "$o" ] && new=1
  if [ $new = 1 ]; then { $LCC $CF -c -o "$o" "$f" 2>&1 | tee "${o%.o}.log"; [ ${PIPESTATUS[0]} = 0 ] || exit 1      # a function used without its BANKED would be called in the wrong bank
    if grep -q 'implicit declaration' "${o%.o}.log"; then echo "STOP: $f calls something nobody declared"; rm -f "$o"; exit 1; fi; } & pids+=($!); fi; done
for p in "${pids[@]}"; do wait $p || exit 1; done
for o in build/obj/bank*.o; do b=$(basename "${o%.o}"); [ -f "build/gen/$b.bin" ] || rm -f "$o"; done
$LCC -Wl-m -Wl-j -Wm-yt0x1B -Wm-yoA -Wm-ya1 -Wm-yC -Wm-yS -Wm-yn"UNKINDLY" -Wl-b_DATA=0xC600 -Wl-g.STACK=0xD000 -o build/unkindly.gbc build/obj/*.o
awk '$1 == "DEF" && $2 ~ /^l__CODE_[1-9]/ { n = $3; sub(/^0x/, "", n); while (length(n) < 5) n = "0" n; if (n > "04000") { print "BANK TOO FULL: " $2 " " $3; bad = 1 } } END { exit bad }' build/unkindly.noi
mkdir -p dist && cp build/unkindly.gbc dist/Unkindly.gbc
ls -la dist/Unkindly.gbc
