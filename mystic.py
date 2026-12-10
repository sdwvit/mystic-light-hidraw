#!/usr/bin/env python3
"""Set MSI Mystic Light (185-byte, report 0x52) motherboard RGB from Linux via hidraw.

Usage: mystic.py white | off | RRGGBB [--save]

Layout follows OpenRGB's MSIMotherboard185Controller. Without --save the change
is lost on power cycle. Needs write access to the hidraw node (udev rule).
"""
import fcntl, glob, os, sys

VID_PID = '00001462:00007C56'   # MSI Mystic Light; change PID for your board
ZONE_OFFSETS = [1, 11, 21, 31, 42, 53, 64, 74, 84, 94, 104, 114, 124, 134, 144, 154, 164, 174]
CORSAIR = 53                     # different struct tail, only effect+colour are touched
SAVE_BYTE = 184
LEN = 185

def ioc(d, t, nr, sz):
    return (d << 30) | (sz << 16) | (ord(t) << 8) | nr

def find():
    for p in glob.glob('/sys/class/hidraw/hidraw*'):
        if VID_PID in open(p + '/device/uevent').read().upper():
            return '/dev/' + os.path.basename(p)
    sys.exit('Mystic Light hidraw device not found')

def main():
    args = [a for a in sys.argv[1:] if a != '--save']
    save = '--save' in sys.argv
    if len(args) != 1:
        sys.exit(__doc__)
    want = args[0].lower()
    off = want == 'off'
    rgb = bytes.fromhex('ffffff' if want == 'white' else '000000' if off else want)
    fd = os.open(find(), os.O_RDWR)
    buf = bytearray(LEN); buf[0] = 0x52
    fcntl.ioctl(fd, ioc(3, 'H', 0x07, LEN), buf)         # read current report
    for o in ZONE_OFFSETS:
        buf[o] = 0 if off else 1                          # 0 disable, 1 static
        buf[o + 1:o + 4] = rgb
        if o != CORSAIR:
            buf[o + 4] = 0x28                             # brightness 100, speed low
            buf[o + 5:o + 8] = rgb
            buf[o + 8] = 0x80                             # use custom colour
    buf[SAVE_BYTE] = 1 if save else 0
    fcntl.ioctl(fd, ioc(3, 'H', 0x06, LEN), bytes(buf))
    print('sent', want, '(saved)' if save else '(not saved)')

if __name__ == '__main__':
    main()
