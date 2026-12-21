Tools and notes for the controller firmware of the Retroid Pocket Nova, from a matching decompile of the stock application (V02.11.001.01, 2026-01-05). The decompile, which rebuilds a byte-identical image, is cerroverb/nova-mcu-decomp. No firmware code or bytes are included here.

The Nova runs the same vendor firmware as the AYN Odin 3, so the decompile started from the Odin 3 one (cerroverb/odin3-controller-mod). docs/firmware-overview.md lists what the Nova firmware does differently, docs/BUILD.md how the image is rebuilt and checked.

The firmware mod is cerroverb/nova-controller-mod.

GPL-3.0-or-later for my own code. The stock firmware belongs to its vendor and is not part of this repository.

To build and check with your own files, set TOOLCHAIN to your Arm Compiler 6.18 folder (holding ac6/6.18/bin) and STOCK_FIRMWARE to your stock file. Without them the tools look under /opt.
