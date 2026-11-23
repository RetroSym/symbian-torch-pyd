# torchhw API

All functions run on the Python thread. They return a Symbian error code (`0` = KErrNone, negative = error) unless noted. Camera operations are asynchronous: open, then poll `cam_state()` while sleeping with `e32.ao_sleep()`. No Python code is ever called from a native callback.

## Lights (HWRM Light API, `CHWRMLight`)

| Function | Notes |
|---|---|
| `light_targets()` | Bit mask of supported targets, or a negative error. Target bits as RetroTorch names them: 1 display, 2 keypad, 4 cover display, 8 cover keypad, 0x10..0x80 extra lights 1-4. Reported on the N79: `0x83`. |
| `light_on(target, intensity=0, duration_ms=0, fade=0)` | Intensity 1..100, `0` = the phone's default. Duration `0` = until switched off. |
| `light_off(target, fade=0)` | |
| `light_blink(target, on_ms, off_ms, intensity=0, duration_ms=0)` | Hardware blinking. |
| `light_status(target)` | `0` unknown, `1` on, `2` off, `3` blinking. |
| `light_reserve(target, reserve=1)` | Keep your setting while other apps are in front. |

## Camera and flash (ECam, `CCamera`, `CCameraAdvancedSettings`)

| Function | Notes |
|---|---|
| `cam_count()` | `CCamera::CamerasAvailable()`. **Do not call while a Canvas is drawing** (closes the app on the N79). |
| `cam_open(index=0, api=2)` | `api` 2 = `CCamera::New2L` (observer 2, advanced settings available after power-on), `1` = classic `CCamera::NewL`. Then poll `cam_state()`. |
| `cam_state()` | `(state, error, info_flash_modes, advanced_flash_modes, viewfinder_frames)`. State: 0 closed, 1 reserving, 2 powering on, 3 ready, 4 failed. Advanced modes is `-1` when that interface is missing. |
| `cam_flash(mode, method=0)` | `mode` = `CCamera::TFlash` bit (0 none, 1 auto, 2 forced, 4 fill-in, 8 red-eye, 0x10 slow front, 0x20 slow rear, 0x40 manual, 0x80 video light). `method` 0 = `CCamera::SetFlashL`, 1 = `CCameraAdvancedSettings::SetFlashMode`. |
| `cam_flash_mode()` | Current mode, `-1` if closed. |
| `cam_viewfinder(on)` | Starts or stops an 80x60 bitmap viewfinder (frames are dropped; only counted). |
| `cam_video(level)` | `0` off, `1` `PrepareVideoCaptureL` (smallest size, first supported format), `2` also `StartVideoCapture`. |
| `cam_close()` | Releases the camera. |

## Misc

`version()` returns `2`. `log()` returns and clears a short text log of native steps and error codes (useful for diagnosing phone-only behaviour). `close()` frees everything; call it on exit.
