#!/usr/bin/env python3
# Rebuild the binary-patched offline installer from the exact supplied original.
from pathlib import Path
import hashlib, sys, tempfile, runpy
if len(sys.argv) != 3:
    raise SystemExit("Usage: python tools/binary-patch/run.py Go2HDR-Setup-2.1.2.exe X20HDR-Offline-Setup.exe")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
ORIGINAL=Path(sys.argv[1]).resolve(); OUTPUT=Path(sys.argv[2]).resolve()
if ORIGINAL == OUTPUT: raise SystemExit("Choose a different output file")
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != "d7638e0610fca4a5d265eea794c534e74c02e3f171bb4e4cf12d96959876f2c8":
    raise SystemExit("Unsupported original installer SHA-256. Refusing to patch.")
PROFILE=ROOT/"profiles"/"X20-PQ.csv"; LICENSE=ROOT/"LICENSE"
with tempfile.TemporaryDirectory(prefix="x20hdr-patch-") as tmp:
    WORK=Path(tmp)
    for step in ("extract.py", "headers.py", "unpack.py", "repack.py", "verify.py"):
        runpy.run_path(str(HERE/step), init_globals=dict(ORIGINAL=ORIGINAL,OUTPUT=OUTPUT,PROFILE=PROFILE,LICENSE=LICENSE,WORK=WORK))
