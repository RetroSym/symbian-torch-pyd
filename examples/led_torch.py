# led_torch.py: switch the camera LED on as a steady "video light" for 10 s,
# using the native torchhw module. Python for S60 1.4.5 (Python 2.2).
#
# Order verified on a Nokia N79: camera API 2 -> viewfinder -> video capture
# prepared -> flash mode EFlashVideoLight (0x80) set with CCamera::SetFlashL.
# (RetroTorch's "Video mode, video light" method.)  Other phones: UNTESTED;
# see docs/N79-FINDINGS.md for the other orders to try.
#
# Run it from the Python script shell AFTER the UI is up. Do not call this
# while a Canvas is redrawing (that closes the app on the N79).
import e32
import appuifw
import torchhw

F_NONE = 0
F_VIDEOLIGHT = 0x80
lock = e32.Ao_lock()


def wait_ready(tries=50):
    for i in range(tries):
        st = torchhw.cam_state()   # (state, error, info_modes, adv_modes, frames)
        if st[0] == 3:             # ECamReady
            return st
        if st[0] == 4:             # ECamFailed
            raise IOError("camera failed, error %d" % st[1])
        e32.ao_sleep(0.1)          # lets the camera callbacks run
    raise IOError("camera did not become ready")


def main():
    err = torchhw.cam_open(0, 2)          # camera 0, CCamera::New2L
    if err:
        appuifw.note(u"cam_open error %d" % err, "error")
        return
    try:
        st = wait_ready()
        appuifw.note(u"flash modes: info 0x%x, advanced %d" % (st[2], st[3]), "info")
        torchhw.cam_viewfinder(1)
        torchhw.cam_video(1)              # PrepareVideoCaptureL
        e = torchhw.cam_flash(F_VIDEOLIGHT, 0)
        print "SetFlashL error", e
        e32.ao_sleep(10)
        torchhw.cam_flash(F_NONE, 0)
        torchhw.cam_video(0)
        torchhw.cam_viewfinder(0)
    finally:
        torchhw.cam_close()
        print torchhw.log()               # the native module's own log


main()
