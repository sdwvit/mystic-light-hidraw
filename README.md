# mystic-light-hidraw

Set the RGB of an MSI motherboard's Mystic Light controller (USB `1462:7c56`, 185-byte
report `0x52`) from Linux, with no Windows and no MSI Center.

Written because OpenRGB skips this controller ("firmware below minimum supported version")
and MSI Center only offers Mystic Light on real MSI hardware (it did not appear in a QEMU VM
with the chip passed through).

```sh
./mystic.py white          # all zones static white, reverts on power cycle
./mystic.py off --save     # all zones off, saved to the chip
./mystic.py ff8800
./mystic.py cycle E15F5E 3E4ECA DCE300 --period 3   # software crossfade loop, not saved
```

Needs write access to the hidraw node, e.g. the udev rules from `openrgb --generate-udev-rules`.

## Notes
- Packet layout is from OpenRGB's `MSIMotherboard185Controller`. The script reads the current
  report, edits every zone block and writes it back, so unknown fields are preserved.
- It sets all zones, not one: a cooler on an unknown ARGB header turned red when only one zone
  was changed, because the chip applies the whole packet.
- Tested on a B550-A PRO (MS-7C56) with a Deepcool AS500 on the ARGB header. Other boards:
  change `VID_PID`; zone layout may differ.
- Use at your own risk; `--save` writes to the controller's flash.

## Licence

MIT, see `LICENSE`. The packet layout is derived from OpenRGB (GPL-2.0-or-later); only the protocol facts were used, no code was copied.
