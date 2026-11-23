# Packaging a PyS60 app with torchhw.pyd (ensymble)

This is the recipe RetroTorch uses, reduced to the essentials. The toolchain itself (compiler, SDK, ensymble notes) is documented in [symbian-s60v3-toolchain](https://github.com/manojanasuri16/symbian-s60v3-toolchain).

```sh
# 1. a self-signed certificate valid 2008-2037 (so it installs even if the phone's date is wrong)
openssl req -x509 -newkey rsa:1024 -sha1 -nodes -not_before 20080101000000Z \
  -not_after 20371231000000Z -subj "/CN=MyTorch" -keyout key.pem -out cert.pem
openssl rsa -in key.pem -traditional -out key.pem      # ensymble needs the traditional format
# KEEP key.pem PRIVATE. Never commit it.

# 2. app folder: default.py is the entry point; other modules sit next to it
mkdir -p build/app root/sys/bin
cp my_launcher.py build/app/default.py
cp out/torchhw.pyd root/sys/bin/

# 3. build the SIS (ensymble 0.29 with Python 2)
python2 ensymble.py py2sis --uid=0xE0000001 --appname=MyTorch --version=1.0.0 \
  --caption=MyTorch --vendor=Me \
  --caps=LocalServices+NetworkServices+ReadUserData+WriteUserData+UserEnvironment \
  --heapsize=4k,4M --extrasdir=root --cert=cert.pem --privkey=key.pem \
  build/app MyTorch.sis </dev/null
```

Notes (from RetroTorch's `build_sis.sh`):

- `--caps` for the app must include every capability of the `.pyd`.
- `--uid` is the app's UID; the `.pyd` has its own UID in the `.mmp`. Pick unused UIDs in `0xE0000000-0xEFFFFFFF`.
- `--extrasdir=root` puts `root/sys/bin/torchhw.pyd` at `\sys\bin\` on the phone.
- `--heapsize=4k,4M` raises the maximum heap for the Python process.
- `</dev/null` stops OpenSSL waiting for a passphrase. Current OpenSSL needs the ensymble patch and the traditional key format described in the toolchain repository.
- Python for S60 1.4.5 must be installed on the phone first. Self-signed installs need *App. mgr. > Settings > Software installation: All* and *Online certificate check: Off*.
- An app installed on a different drive from Python (e.g. the memory card) closes at once unless `\resource\apps\appuifwmodule.rsc` exists on that drive; see [RetroTorch's `pys60/card/README.md`](https://github.com/manojanasuri16/RetroTorch/blob/main/pys60/card/README.md).
