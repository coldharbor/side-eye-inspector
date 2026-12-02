#!/usr/bin/python3
"""Create the standard side-eye test folder.

Every implementation being compared gets run against the SAME files, so the
comparison measures the tool and not the choice of test case.

    python3 side-eye-testfiles.py [target-dir]      (default /tmp/side-eye-test)
"""
import os
import pathlib
import shutil
import sys

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/side-eye-test")
shutil.rmtree(out, ignore_errors=True)
out.mkdir(parents=True)

shutil.copy("/bin/ls", out / "invoice.pdf")                 # extension lies: ELF named .pdf
(out / "notes.txt").write_text("plain notes\n")              # honest text file
s = out / "hello.sh"; s.write_text("#!/bin/sh\necho hello\n"); os.chmod(s, 0o755)
(out / "invoice\u202egnp.txt").write_text("bidi in the name\n")   # U+202E inside the filename
(out / "image.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)
(out / "doc.pdf").write_bytes(b"%PDF-1.4\n% fake but honest\n")
z = out / "downloaded.zip"; z.write_bytes(b"PK\x03\x04" + b"\x00" * 64)
try:
    os.setxattr(z, "user.xdg.origin.url", b"http://203.0.113.9/downloaded.zip")
except OSError:
    pass
os.symlink("/etc/hostname", out / "link-outside-home")
os.symlink("nowhere", out / "broken-link")

fake = out / "fakebin"; fake.mkdir()
shutil.copy("/bin/ls", fake / "ls"); os.chmod(fake / "ls", 0o755)

print("created:", out)
for p in sorted(out.iterdir()):
    print("   ", p.name)
print()
print("Run every implementation against these same paths, e.g.:")
for p in sorted(out.iterdir()):
    print("    <tool> %s" % p)
print("    <tool> %s      # with %s first on PATH" % (fake / "ls", fake))
