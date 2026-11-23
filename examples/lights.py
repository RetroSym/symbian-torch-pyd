# lights.py: HWRM lights (display, keypad, extra targets) from PyS60.
import e32
import torchhw

mask = torchhw.light_targets()       # bit mask of supported targets (N79: 0x83)
print "targets 0x%x" % mask          # 1 display, 2 keypad, 0x80 custom target 4 on the N79
if mask & 2:
    torchhw.light_on(2, 100)         # keypad light, intensity 1..100 (0 = default)
    e32.ao_sleep(2)
    torchhw.light_blink(2, 300, 300, 100, 3000)   # 300 ms on / off for 3 s
    e32.ao_sleep(3.5)
    torchhw.light_off(2)
torchhw.light_on(1, 0, 0, 1)         # give the display back to the phone (default intensity)
torchhw.close()
