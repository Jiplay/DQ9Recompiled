#!/usr/bin/env python3
"""Minimal VCDIFF (RFC 3284) decoder for xdelta3 patches without secondary
compression. usage: vcdiff.py SOURCE PATCH OUT"""
import sys


def build_table():
    # Default code table (RFC 3284 section 5.6). type: 0 NOOP 1 ADD 2 RUN 3 COPY
    t = [None] * 256
    t[0] = ((2, 0, 0), (0, 0, 0))
    i = 1
    for size in range(0, 18):
        t[i] = ((1, size, 0), (0, 0, 0)); i += 1
    for mode in range(9):
        t[i] = ((3, 0, mode), (0, 0, 0)); i += 1
        for size in range(4, 19):
            t[i] = ((3, size, mode), (0, 0, 0)); i += 1
    for mode in range(6):
        for asize in range(1, 5):
            for csize in range(4, 7):
                t[i] = ((1, asize, 0), (3, csize, mode)); i += 1
    for mode in range(6, 9):
        for asize in range(1, 5):
            t[i] = ((1, asize, 0), (3, 4, mode)); i += 1
    for mode in range(9):
        t[i] = ((3, 4, mode), (1, 1, 0)); i += 1
    assert i == 256
    return t


TABLE = build_table()


def varint(buf, pos):
    v = 0
    while True:
        b = buf[pos]; pos += 1
        v = (v << 7) | (b & 0x7F)
        if not b & 0x80:
            return v, pos


def decode(source, patch, out=None):
    """The target of `patch` applied to `source`; also written to `out`."""
    assert patch[:3] == b"\xd6\xc3\xc4", "not VCDIFF"
    hdr = patch[4]; pos = 5
    if hdr & 1:
        raise SystemExit("secondary compression not supported")
    if hdr & 2:
        raise SystemExit("custom code table not supported")
    if hdr & 4:
        n, pos = varint(patch, pos); pos += n
    target = bytearray()
    while pos < len(patch):
        win = patch[pos]; pos += 1
        seg = b""
        if win & 3:
            seg_len, pos = varint(patch, pos)
            seg_pos, pos = varint(patch, pos)
            seg = source[seg_pos:seg_pos + seg_len] if win & 1 else bytes(target[seg_pos:seg_pos + seg_len])
        _, pos = varint(patch, pos)  # delta length
        tlen, pos = varint(patch, pos)
        delta_ind = patch[pos]; pos += 1
        assert delta_ind == 0, "compressed sections not supported"
        dlen, pos = varint(patch, pos)
        ilen, pos = varint(patch, pos)
        alen, pos = varint(patch, pos)
        if win & 4:
            pos += 4  # adler32
        data = patch[pos:pos + dlen]; pos += dlen
        inst = patch[pos:pos + ilen]; pos += ilen
        addr = patch[pos:pos + alen]; pos += alen
        dp = ip = ap = 0
        near = [0] * 4; ni = 0; same = [0] * (256 * 3)
        win_t = bytearray()
        S = len(seg)
        while ip < len(inst):
            code = inst[ip]; ip += 1
            for typ, size, mode in TABLE[code]:
                if typ == 0:
                    continue
                if size == 0:
                    size, ip = varint(inst, ip)
                if typ == 1:
                    win_t += data[dp:dp + size]; dp += size
                elif typ == 2:
                    win_t += data[dp:dp + 1] * size; dp += 1
                else:
                    here = S + len(win_t)
                    if mode == 0:
                        a, ap = varint(addr, ap)
                    elif mode == 1:
                        v, ap = varint(addr, ap); a = here - v
                    elif mode < 6:
                        v, ap = varint(addr, ap); a = near[mode - 2] + v
                    else:
                        a = same[(mode - 6) * 256 + addr[ap]]; ap += 1
                    near[ni] = a; ni = (ni + 1) % 4
                    same[a % (256 * 3)] = a
                    if a + size <= S:
                        win_t += seg[a:a + size]
                    else:
                        for k in range(size):
                            p = a + k
                            win_t.append(seg[p] if p < S else win_t[p - S])
        assert len(win_t) == tlen, (len(win_t), tlen)
        target += win_t
    if out:
        with open(out, "wb") as f:
            f.write(target)
    return bytes(target)


if __name__ == "__main__":
    src = open(sys.argv[1], "rb").read()
    pat = open(sys.argv[2], "rb").read()
    decode(src, pat, sys.argv[3])
