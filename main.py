#!/usr/bin/env python3
"""Ship the Monday 7 December 2026 world-news poster.

Reads ``image.png`` sitting next to this script, checks that it is a
whole, valid PNG of exactly 1024x1024 pixels and at most 1 MiB, then
copies its bytes unchanged to ``entry.png`` inside the output
directory (``MAKEFUN_OUTPUT_DIR`` when set, else ``/output``).

Standard library only, so it runs in the grader's fresh container
with no network and a read-only repository. Running it twice writes
the same bytes both times.

Exit 0 when the copy lands, exit 1 with a message on stderr when
any check fails.
"""

import hashlib
import os
import struct
import sys
import zlib

WANT_W = 1024
WANT_H = 1024
MAX_BYTES = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    """Report the failure and stop with exit code 1."""
    print("error: " + msg, file=sys.stderr)
    raise SystemExit(1)


def check_magic(blob):
    if blob[: len(PNG_MAGIC)] != PNG_MAGIC:
        fail("image.png is not a PNG file (bad signature)")


def check_bytes(blob):
    if len(blob) > MAX_BYTES:
        fail("image.png is %d bytes, over the 1048576 byte limit"
             % len(blob))


def read_dimensions(blob):
    """Walk the PNG chunks, verify every CRC, return (width, height).

    Refuses a file whose first chunk is not IHDR, whose IHDR is not
    13 bytes, whose bit depth is not 8, whose colour type is not RGB
    or RGBA, or whose data ends before the IEND chunk.
    """
    pos = len(PNG_MAGIC)
    first = True
    width = height = None
    saw_iend = False
    while pos + 8 <= len(blob):
        (length,) = struct.unpack(">I", blob[pos:pos + 4])
        ctype = blob[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(blob):
            fail("image.png is truncated inside a %s chunk"
                 % ctype.decode("latin-1"))
        data = blob[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", blob[pos + 8 + length:end])
        if zlib.crc32(ctype + data) & 0xFFFFFFFF != crc:
            fail("image.png has a bad CRC in its %s chunk"
                 % ctype.decode("latin-1"))
        if first:
            if ctype != b"IHDR":
                fail("image.png does not start with an IHDR chunk")
            if length != 13:
                fail("image.png has a %d-byte IHDR, expected 13" % length)
            width, height, depth, ctype_no = struct.unpack(">IIBB", data[:10])
            if depth != 8:
                fail("image.png has bit depth %d, expected 8" % depth)
            if ctype_no not in (2, 6):
                fail("image.png has colour type %d, expected 2 or 6"
                     % ctype_no)
            first = False
        if ctype == b"IEND":
            saw_iend = True
            if end != len(blob):
                fail("image.png has %d trailing bytes after IEND"
                     % (len(blob) - end))
            break
        pos = end
    if first:
        fail("image.png holds no chunks at all")
    if not saw_iend:
        fail("image.png has no IEND chunk")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.png")
    try:
        with open(src, "rb") as fh:
            blob = fh.read()
    except OSError as exc:
        fail("cannot read image.png: %s" % exc)
    check_magic(blob)
    check_bytes(blob)
    width, height = read_dimensions(blob)
    if (width, height) != (WANT_W, WANT_H):
        fail("image.png is %dx%d, expected %dx%d"
             % (width, height, WANT_W, WANT_H))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(blob)
    digest = hashlib.sha256(blob).hexdigest()
    # Re-read the copy and confirm it is byte-identical: a second run
    # must write the same bytes, and a partial write must not pass.
    with open(dest, "rb") as fh:
        back = fh.read()
    if back != blob:
        fail("entry.png read back different from image.png")
    if min(width, height) < 800:
        fail("short side is %d px, below the 800 px minimum"
             % min(width, height))
    print("wrote %s (%d bytes, sha256 %s)" % (dest, len(blob), digest))


if __name__ == "__main__":
    main()
