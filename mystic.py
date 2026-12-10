#!/usr/bin/env python3
"""Set MSI Mystic Light (185-byte, report 0x52) motherboard RGB from Linux via hidraw.

Usage: mystic.py white | off | RRGGBB [--save]
       mystic.py cycle RRGGBB RRGGBB ... [--period SECONDS_PER_COLOUR]   (software crossfade loop, never saved)

Layout follows OpenRGB's MSIMotherboard185Controller. Without --save the change
is lost on power cycle. Needs write access to the hidraw node (udev rule).
"""
import fcntl, glob, math, os, sys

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

def fill(buf, rgb, off=False):
    for o in ZONE_OFFSETS:
        buf[o] = 0 if off else 1                          # 0 disable, 1 static
        buf[o + 1:o + 4] = rgb
        if o != CORSAIR:
            buf[o + 4] = 0x28                             # brightness 100, speed low
            buf[o + 5:o + 8] = rgb
            buf[o + 8] = 0x80                             # use custom colour

def cycle(colours, period):
    import time
    fd = os.open(find(), os.O_RDWR)
    buf = bytearray(LEN); buf[0] = 0x52
    fcntl.ioctl(fd, ioc(3, 'H', 0x07, LEN), buf)
    buf[SAVE_BYTE] = 0                                    # never write flash from a loop
    cs = [bytes.fromhex(c.lstrip('#')) for c in colours]
    steps = max(1, int(period * 20))
    while True:
        for i, a in enumerate(cs):
            b = cs[(i + 1) % len(cs)]
            for k in range(steps):
                t = (1 - math.cos(math.pi * k / steps)) / 2   # ease in/out
                fill(buf, bytes(round(a[j] + (b[j] - a[j]) * t) for j in range(3)))
                fcntl.ioctl(fd, ioc(3, 'H', 0x06, LEN), bytes(buf))
                time.sleep(period / steps)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'cycle':
        a = sys.argv[2:]; period = 3.0
        if '--period' in a:
            i = a.index('--period'); period = float(a[i + 1]); del a[i:i + 2]
        return cycle(a, period)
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
    fill(buf, rgb, off)
    buf[SAVE_BYTE] = 1 if save else 0
    fcntl.ioctl(fd, ioc(3, 'H', 0x06, LEN), bytes(buf))
    print('sent', want, '(saved)' if save else '(not saved)')

if __name__ == '__main__':
    main()
