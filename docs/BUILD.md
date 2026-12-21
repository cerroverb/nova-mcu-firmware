Rebuilding the stock Nova controller application from the decompiled source and checking it byte for byte. The decompiled source (src/) is the vendor's code and is not part of this repository, so these steps need a copy of it in the working tree.

The result is build/nova.bin, 18704 bytes, sha256 8a66cd6298b67e1732a1bdb11903a15d566d8bb628a74cab5651587e4fde3652, the stock /vendor/firmware/mcuapp_firmware.bin V02.11.001.01 of the Retroid Pocket Nova (also in TheMuppets/proprietary_vendor_retroidpocket_RPN, lineage-24.0). The image is linked at 0x08002800, behind the 10 KB bootloader, which is not part of it.

The tools are these.

- Arm Compiler for Embedded 6.18 (build 22), Linux aarch64, root-owned under /opt/odin3-mcu-matchcheck/toolchain/ac6/6.18 (the path the Odin 3 mod uses). armclang, armasm, armlink and fromelf are used.
- GigaDevice GD32E23x firmware library V1.0.0 and startup file V1.0.0 (BSD-3-Clause), part of the decompiled tree.
- Python 3 for build/compare.py and python-capstone for the tools. The cmp and sha256sum checks need neither.
- The stock image, root-owned and read-only, at /opt/nova-mcu-answer-key/mcuapp_firmware.bin. It is only compared against, never used as build input.

The compiler and linker settings are the ones of the Odin 3 image.

- armclang --target=arm-arm-none-eabi -mcpu=cortex-m0 -Os -fshort-enums -fshort-wchar -g for every src/**/*.c.
- armasm --cpu=Cortex-M0 --apcs=interwork --pd "__MICROLIB SETA 1" for src/startup/startup_gd32e23x.s.
- armlink --cpu=Cortex-M0 --library_type=microlib --strict --scatter=build/nova.sct, then fromelf --bin. nova.sct is the Keil default layout for IROM1 0x08002800 size 0xD800 and IRAM1 0x20000000 size 0x2000.
- The object order on the armlink command line decides only the order of the string pool. main.o, protocol.o, kth577x.o and iic_pins.o go first, then all others. build/link.sh does this.

Porting from the Odin 3 decompile. build/align.py places every function of the Odin 3 build in the Nova image, build/remap.py turns that into an address map (functions, and data addresses from the literal pools of functions whose code is the same), build/remap_src.py rewrites the ledgers and symbol files with it, and build/realdiff.py and build/fdiff.py show the functions whose code differs.

The build and the checks, from the repository root.

```
echo "=== build and compare, the second line must read in place 18704/18704 bytes equal ==="
build/link.sh
echo "=== the file itself ==="
cmp build/nova.bin /opt/nova-mcu-answer-key/mcuapp_firmware.bin && sha256sum build/nova.bin
echo "=== per function, 166 functions in the ledgers ==="
for g in . drivers i2c_kth main protocol; do tools/check.sh $g | tail -n 1; done
```

Result on 2026-12-21. 18704/18704 bytes equal in place, cmp silent, ledgers 1 of 1, 68 of 68, 58 of 58, 26 of 26 and 13 of 13, 166 of 166 in total. cmp is the authority.
