Retroid Pocket Nova controller MCU application firmware, what differs from the AYN Odin 3 (state 2026-12-21)

This describes the stock application image mcuapp_firmware.bin (18704 bytes, linked at 0x08002800, version V02.11.001.01 of 2026-01-05, sha256 8a66cd6298b67e1732a1bdb11903a15d566d8bb628a74cab5651587e4fde3652) as reconstructed in the matching decompile cerroverb/nova-mcu-decomp. Everything not listed here works as in the Odin 3 image 10.001.01, described in cerroverb/odin3-controller-mod docs/firmware-overview.md, docs/input-path.md and docs/update-interface.md (its addresses are those of the Odin 3 image). Addresses below are Nova image addresses. Nothing here was measured on hardware.

Image

- Same chip, library, compiler (Arm Compiler 6.18, microlib) and layout as the Odin 3 image. 154 of the 164 Odin 3 functions come from unchanged source.
- RAM. 0x68 bytes of initialised data, 0x10c0 bytes of zeroed data from 0x20000068 including the 0x800 byte stack, initial stack pointer 0x20001128. The 8 more bytes are two new bytes at 0x20000772 and 0x20000773, which move every later variable by 4.

Left stick mounting direction (new)

- left_cal_direction (0x20000772) holds a direction for the left stick sensor, 0 (top) or 3 (down). It is 0 after reset.
- Android command 0xb0 ("convert xy") stores data[1] there through set_left_direction (0x08006198) and prints "convert xy <value>" on the debug UART. The command has no reply and no length check.
- data_set_left_direction (0x08003fd0) runs on every report, right after read_key in joystick_process (0x08004eb0). It selects the left sensor bus and, when the direction differs from the last one applied (left_cal_direction_applied, 0x20000773), reads sensor register 0x04 (setup), sets its high bits 0xc0 for direction 0 or clears them for direction 3, writes it back and prints which direction it applied on the debug UART. Other direction values change nothing.
- data_set_mode (0x0800403c), run when a left stick calibration starts, does the same register update for the current direction. In the Odin 3 it always set the 0xc0 bits.
- processWriteCalibration (0x08005788) no longer sets the 0xc0 bits of the left sensor after a calibration, it only sets the low bits 0x03, as before for the right sensor.

Other changes

- data_reset_all (0x08003f48) waits 30 ms (delay_ms) after the first setup register write, before it clears the other sensor registers.
- transform_stick_data (0x08006480) scales the raw axes in calibration reports by 5.0 instead of 6.8, (value - 1024) * 5.0.
- The version string names 11.001.01 and a build time on 2026-01-05.
- The source line numbers in the log messages moved (protocol messages +5, the raw sensor read messages +1).

The report path, its timing and the update protocol are unchanged.
