# What was found on a real Nokia N79

Everything here was observed on one **Nokia N79 (S60 3rd Edition FP2, PyS60 1.4.5)** while building [RetroTorch](https://github.com/manojanasuri16/RetroTorch) (2026-11). Other phones and firmware: **untested**.

## The camera LED as a torch

- The camera reports **video light** (`EFlashVideoLight`, 0x80) as a supported flash mode, in both `CCamera::CameraInfo` and `CCameraAdvancedSettings::SupportedFlashModes`. Setting it (`SetFlashL(0x80)` or `SetFlashMode(0x80)`) returns `KErrNone`.
- **But the LED stays dark while the camera is idle.** What lit it: **video mode**. That is `cam_open(0, 2)` (New2L), `cam_viewfinder(1)`, `cam_video(1)` (`PrepareVideoCaptureL`), then `cam_flash(0x80, 0)`. This is the "Video mode, video light" method, the first one RetroTorch tries.
- Nokia's own camera app's "video light" works, but third-party torch apps written for other phones did not light the LED on this N79.
- RetroTorch keeps nine ways in `LED_METHODS` (api 1/2, `SetFlashL` vs advanced settings, viewfinder on/off, video prepared/started, forced flash). On the N79 the Video-mode method is the one confirmed. The other eight are **unverified** (they were not confirmed to light the LED on the N79).
- The camera is a shared resource: if another app takes it, ECam sends `KUidECamEventCameraNoLongerReserved`; the module then reports state 4 (failed) with `KErrInUse`.

## Lights

- `CHWRMLight::SupportedTargets()` returned `0x83` on the N79: display, keypad, and "extra light 4" (0x80). Keypad and extra light were switched on and off successfully from Python. What the extra light is physically was not established.
- To hand a light back to the phone, call `light_on(target, 0, 0, 1)` (default intensity, fade) then `light_off(target)`.

## Crashes: touch hardware only after the UI is up

Calling any camera API while a `Canvas` redraw is running (even `CCamera::CamerasAvailable()`, or importing PyS60's `camera` module) closed the app **with no Python exception**. RetroTorch therefore: (a) never touches hardware from a redraw callback, (b) starts risky hardware steps after the UI is shown, and (c) uses a **crash guard**: write a marker file before a risky step, delete it after; if the marker exists at the next start, the app knows that step killed it and leaves that hardware switched off.

## Build facts for PyS60 1.4.5 native modules

- `TARGET torchhw.pyd`, `TARGETTYPE dll`, `UID 0x1000008d <your uid>`. The UID in `group/torchhw.mmp` is `0xE7A3D5C5` (the author's test range): **change it to your own**; two binaries with the same UID make the phone refuse the install.
- `eabi/torchhw.def` exports `inittorchhw @ 1 NONAME` (ordinal 1); `NOSTRICTDEF` in the `.mmp`. PyS60 loads the module and calls ordinal 1.
- The module has writable static data (`g_cam`, `g_light`, the log buffer), so the `.mmp` has `EPOCALLOWDLLDATA`. The linker still warns "contains uninitialized writable data" (seen in the build log); it built and ran on the phone.
- Capabilities: a `.pyd` needs at least the capabilities of the process loading it. The `.mmp` asks for the self-signable set `LocalServices NetworkServices ReadUserData WriteUserData UserEnvironment` (UserEnvironment covers the camera). Whether every light works with these on a stock (non-unlocked) phone was **not tested**; the N79 used was unlocked.
- Libraries: `python222.lib euser.lib hwrmlightclient.lib ecam.lib ecamadvsettings.lib fbscli.lib`. `ecamadvancedsettings.h` is not in the plain S60 3.2 SDK: it comes from the *S60 3rd Edition FP2 API Plug-In Pack* (the toolchain repo's `setup.sh` installs it).
- Python 2.2 C API: no `PyBool`.
