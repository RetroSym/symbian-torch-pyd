# symbian-torch-pyd

**torchhw**: a native Python for S60 1.4.5 extension module (`.pyd`, Symbian C++) that gives Python control of the hardware PyS60 does not expose: the **camera LED flash as a steady torch**, the **HWRM lights** (display backlight, keypad light, extra light targets, with intensity and hardware blinking) and **ECam** flash modes, viewfinder and video-capture preparation.

It is the native part of [RetroTorch](https://github.com/RetroSym/RetroTorch), a torch app for Nokia S60v3 phones, extracted so it can be reused in other S60 3rd Edition apps. It is also a compact, real-world example of a PyS60 `.pyd` that talks to asynchronous Symbian services (see "Design" below).

## Status

| Item | Status |
|---|---|
| Builds with the GnuPoc + GCCE 3.4.3 + S60 3.2 SDK toolchain | **Built from this repository's layout** (2026-11, `build.sh`; produced `torchhw.pyd`, about 7 KB) |
| LED video light, keypad light and extra light on a **Nokia N79** (S60 3rd FP2, unlocked) | **Verified** inside RetroTorch (the module in this repo is that code; this exact rebuild was not re-run on the phone) |
| Other S60 3rd FP2 phones (N85, N96, N78, E75, 5320, ...) | **Untested** |
| S60 3rd FP1 / original 3rd (N82, N95, N73, ...) | **Untested**; needs the FP2 API Plug-In Pack headers to compile and the `ecamadvsettings` library to exist on the phone, which is not guaranteed |
| S60 5th Edition, Symbian^3, PyS60 2.x | **Untested**, not supported (different Python ABI) |
| Stock (non-unlocked) phone | The module uses only self-signable capabilities, but light/LED behaviour on a stock phone was **not tested** |

Which light targets and flash modes a phone supports is reported by the module itself (`light_targets()`, `cam_state()`), so you can probe an unknown phone.

## Layout

```
src/torchhw.cpp     the module (HWRM lights + ECam), about 520 lines
group/              bld.inf, torchhw.mmp (UID, capabilities, libraries)
eabi/torchhw.def    export list: inittorchhw at ordinal 1
build.sh            builds out/torchhw.pyd with the symbian-s60v3-toolchain
examples/           led_torch.py (LED on for 10 s), lights.py (keypad/display)
docs/API.md         every function
docs/N79-FINDINGS.md  what was observed on a real N79, and the build rules learned
docs/PACKAGING.md   ensymble py2sis recipe for an app that ships the .pyd
tools/check_py22.py checks Python files for Python 2.2 compatibility (for your app code)
```

## Build

1. Set up the toolchain once: [symbian-s60v3-toolchain](https://github.com/RetroSym/symbian-s60v3-toolchain) (`setup.sh`). It provides GnuPoc, the CSL GCCE 3.4.3 compiler, the S60 3.2 SDK, the PyS60 1.4.5 SDK plugin and the **FP2 API Plug-In Pack** that contains `ecamadvancedsettings.h`.
2. Build:

```sh
TOOLCHAIN=/path/to/symbian-s60v3-toolchain sh build.sh   # -> out/torchhw.pyd
```

3. **Change the UID** in `group/torchhw.mmp` (`0xE7A3D5C5` is the author's) to one of your own in the test range `0xE0000000-0xEFFFFFFF`; duplicate UIDs make the phone refuse to install.
4. Package it with your app: see [docs/PACKAGING.md](docs/PACKAGING.md). The file must end up in `\sys\bin\` on the phone, so it can only come from a `.sis`.

## Quick example (on the phone)

```python
import e32, torchhw

print "light targets 0x%x" % torchhw.light_targets()      # N79: 0x83
torchhw.light_on(2, 100)             # keypad light at full intensity
e32.ao_sleep(2)
torchhw.light_off(2)

torchhw.cam_open(0, 2)               # camera 0, CCamera::New2L
while torchhw.cam_state()[0] != 3:   # wait for "ready" (callbacks need ao_sleep)
    e32.ao_sleep(0.1)
torchhw.cam_viewfinder(1)            # N79: the LED only lit in video mode
torchhw.cam_video(1)
torchhw.cam_flash(0x80, 0)           # EFlashVideoLight
e32.ao_sleep(10)
torchhw.cam_flash(0, 0); torchhw.cam_video(0); torchhw.cam_viewfinder(0)
torchhw.cam_close(); torchhw.close()
```

Full API: [docs/API.md](docs/API.md). Complete script: `examples/led_torch.py`.

## Design

- **No callbacks into Python.** Camera events arrive through the active scheduler while Python sleeps in `e32.ao_sleep` or an `Ao_lock`; they only update plain state that Python polls with `cam_state()`.
- **One native object per resource**, created lazily (`g_light`, `g_cam`); `close()` frees both.
- **A small native log** (`torchhw.log()`) records each step and Symbian error code, so phone-only failures can be diagnosed from the app's own log file.
- **Writable static data** needs `EPOCALLOWDLLDATA`; export at **ordinal 1** (`inittorchhw`) with `NOSTRICTDEF`.

## Important pitfalls

- On the N79 the LED only lit in **video mode** (viewfinder + prepared video capture + `EFlashVideoLight`); setting the flash mode alone returns success but the LED stays dark.
- **Never call camera functions while a Canvas is being drawn**: the app closes without a Python error. See [docs/N79-FINDINGS.md](docs/N79-FINDINGS.md) for the crash-guard pattern.
- Another app taking the camera puts the module in the failed state (`KErrInUse`); re-open.

## Limitations

- Torch/video-light behaviour differs between phones; only the N79 is verified.
- No still capture, no video recording to a file (frames are discarded), no front camera handling beyond the camera index.
- The module logs to an in-memory buffer only (2 KB, newest half kept).

## Related

- [RetroTorch](https://github.com/RetroSym/RetroTorch): the app using this module.
- [symbian-s60v3-toolchain](https://github.com/RetroSym/symbian-s60v3-toolchain): the build toolchain.
- [localsend-py22](https://github.com/RetroSym/localsend-py22): another reusable component from the same N79 apps.

## Credit

If you build on this, a link back to this repository is appreciated.

## Licence

MIT, see `LICENSE`. RetroTorch is MIT as well.

## Credits and third-party notices

- The Symbian, S60, HWRM and ECam APIs belong to Nokia / Symbian Foundation; the headers are used from the S60 SDKs and are **not** included here.
- [Python for S60](https://sourceforge.net/projects/pys60/) by Nokia (not included).
- [GnuPoc](https://www.martin.st/symbian/) by Martin Storsjö and the CodeSourcery GCCE toolchain, via the toolchain repository.

## Part of the RetroArchive ecosystem

Extracted from [RetroTorch](https://github.com/RetroSym/RetroTorch). All apps, guides and open-source repos are listed on [RetroArchive](https://retrosym.github.io/RetroArchive/) (see the [Open source page](https://retrosym.github.io/RetroArchive/opensource/)); the build toolchain is [symbian-s60v3-toolchain](https://github.com/RetroSym/symbian-s60v3-toolchain).
