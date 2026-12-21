#!/bin/sh
# Full-image build from src/ only: compiles every src/**/*.c (compile.sh), assembles the GD32 startup
# file, links with microlib like a Keil MDK project, converts to a binary and compares it with the
# answer key by region (compare.py).
set -eu
# TOOLCHAIN and STOCK_FIRMWARE override the default places under /opt
TC=${TOOLCHAIN:-/opt/odin3-mcu-matchcheck/toolchain}/ac6/6.18/bin
KEY=${STOCK_FIRMWARE:-/opt/nova-mcu-answer-key/mcuapp_firmware.bin}
cd "$(dirname "$0")"
# key function starts and extents (BL and vector targets), for the comparison
python3 -I ../tools/functions.py "$KEY" > key-functions.txt
# firmware addresses of every name in src (symbol files and ledgers), for the comparison
{ cat ../src/symbols.txt ../src/*/symbols.txt
  cat ../src/ledger.tsv ../src/*/ledger.tsv | awk -F'\t' 'NF>3 {printf "%08x %s\n", strtonum("0x" $1)+1, $3}'
  cat libnames.txt
} | grep -v '^#' | grep . | sort -u > names-all.txt
rm -rf obj
./compile.sh
"$TC/armasm" --cpu=Cortex-M0 --apcs=interwork --pd "__MICROLIB SETA 1" -o obj/startup.o ../src/startup/startup_gd32e23x.s 2>&1 | grep -v -e A1950W -e "^0 Errors, 1 Warning" || true
# input order decides only the order of the string pool: armlink keeps one .rodata.str1.1 section per object in
# input order, sorts the strings inside each section by their reversed text (tail merging) and keeps the first copy
# of a duplicate. The objects with strings go in the order the image has them, the others follow
FIRST="obj/main_main.o obj/protocol_protocol.o obj/i2c_kth_kth577x.o obj/i2c_kth_iic_pins.o"
REST=$(ls obj/*.o | grep -vxF "$(echo "$FIRST" | tr ' ' '\n')")
"$TC/armlink" --cpu=Cortex-M0 --library_type=microlib --strict --scatter=nova.sct \
  --map --symbols --list=nova.map --info=sizes,totals,unused -o nova.axf $FIRST $REST
"$TC/fromelf" --bin -o nova.bin nova.axf
python3 -I compare.py nova.bin "$KEY" nova.axf key-functions.txt names-all.txt
