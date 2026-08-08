#!/usr/bin/env bash
# Program the A7S cyberdeck RP2040-Zero: copy input/code_deck.py -> CIRCUITPY/code.py.
#
# SAFETY: the RP2040-Zero's 5V pin ties straight to its USB VBUS and there is no
# diode, so plugging its USB while the shield is mated to a powered A7S
# back-drives the +5V rail. Only run this with the A7S unpowered/unmated.
#
#   ./deck_flash.sh            # detect + copy + verify
#   ./deck_flash.sh --status   # just report what's plugged in
set -uo pipefail

SRC="${SRC:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/code_deck.py}"
bold=$'\e[1m'; dim=$'\e[2m'; grn=$'\e[32m'; red=$'\e[31m'; amb=$'\e[33m'; rst=$'\e[0m'

find_mount() {  # echo mountpoint for a filesystem label, or nothing
  local label="$1" mp
  mp=$(lsblk -rno LABEL,MOUNTPOINT | awk -v l="$label" '$1==l && $2!="" {print $2; exit}')
  [ -n "$mp" ] && { printf '%s' "$mp"; return 0; }
  for p in "/run/media/$USER/$label" "/media/$USER/$label" "/mnt/$label"; do
    [ -d "$p" ] && { printf '%s' "$p"; return 0; }
  done
  return 1
}

find_unmounted() {  # echo /dev/... for an unmounted partition with this label
  lsblk -rno LABEL,MOUNTPOINT,PATH | awk -v l="$1" '$1==l && NF==2 {print $2; exit}'
}

status() {
  echo "${bold}RP2040-Zero status${rst}"
  local cp bl tty
  cp=$(find_mount CIRCUITPY) || cp=""
  bl=$(find_mount RPI-RP2) || bl=""
  tty=$(ls /dev/ttyACM* 2>/dev/null | head -1)
  if [ -n "$bl" ]; then
    echo "  ${amb}BOOTSEL bootloader mounted at $bl${rst}"
    echo "  ${dim}=> no CircuitPython installed (or BOOTSEL was held). Drop a UF2 here.${rst}"
  fi
  if [ -n "$cp" ]; then
    echo "  ${grn}CIRCUITPY mounted at $cp${rst}"
    [ -f "$cp/boot_out.txt" ] && sed 's/^/    /' "$cp/boot_out.txt"
    if [ -f "$cp/code.py" ]; then
      echo "    code.py: $(stat -c %s "$cp/code.py") bytes, $(stat -c %y "$cp/code.py" | cut -d. -f1)"
      head -1 "$cp/code.py" | sed 's/^/    first line: /'
    else
      echo "    ${amb}no code.py on the device${rst}"
    fi
  fi
  [ -n "$tty" ] && echo "  ${grn}serial console: $tty${rst}"
  if [ -z "$cp$bl$tty" ]; then
    echo "  ${red}nothing detected${rst} — plug the RP2040-Zero's USB-C into this laptop"
    echo "  ${dim}(A7S unpowered/unmated). Hold BOOTSEL while plugging to force the bootloader.${rst}"
    local un
    un=$(find_unmounted CIRCUITPY); [ -n "$un" ] && echo "  ${amb}CIRCUITPY present but unmounted at $un${rst}"
    un=$(find_unmounted RPI-RP2);   [ -n "$un" ] && echo "  ${amb}RPI-RP2 present but unmounted at $un${rst}"
    return 1
  fi
  return 0
}

[ "${1:-}" = "--status" ] && { status; exit $?; }

[ -f "$SRC" ] || { echo "${red}source firmware not found: $SRC${rst}"; exit 1; }

CP=$(find_mount CIRCUITPY) || {
  echo "${red}CIRCUITPY not mounted.${rst}"; echo; status; exit 1
}

echo "${bold}source${rst} $SRC  ${dim}($(stat -c %s "$SRC") bytes)${rst}"
echo "${bold}target${rst} $CP/code.py"
if [ -f "$CP/code.py" ]; then
  if cmp -s "$SRC" "$CP/code.py"; then
    echo "${grn}already identical — nothing to do${rst}"; exit 0
  fi
  bak="$CP/code.py.bak"
  cp -f "$CP/code.py" "$bak" && echo "${dim}previous code.py backed up -> $bak${rst}"
fi

cp -f "$SRC" "$CP/code.py" || { echo "${red}copy failed${rst}"; exit 1; }
sync
if cmp -s "$SRC" "$CP/code.py"; then
  echo "${grn}${bold}written + verified${rst} — the board auto-reloads and starts reporting."
  echo "${dim}Watch it with: ./deck_bench.py${rst}"
else
  echo "${red}verify FAILED — copied file differs${rst}"; exit 1
fi
