import os
import sys
from collections import deque

_T = bytes(1 if i == 35 else 0 for i in range(256))


def _wall(padded):
    # translate: '#' -> 1, else 0 (one byte per cell). int.from_bytes puts
    # cell i's bit at position 8*i; bin()[::-1][::8] picks every 8th bit,
    # giving cell 0 first, so int(..., 2) on the reversed string packs it.
    sp = int.from_bytes(bytes(padded).translate(_T), "little")
    s = bin(sp)[2:][::-1][::8]
    return int(s[::-1], 2) if s else 0


def _solve_bits(wall, full, sbit, ebit, w):
    # Bidirectional bitset BFS: expand the smaller frontier by cell count,
    # so a walled-off pocket dies in a few layers instead of flooding the grid.
    vs = wall | sbit
    ve = wall | ebit
    ns = full ^ vs
    ne = full ^ ve
    fs = sbit
    fe = ebit
    ds = de = 0
    while fs and fe:
        if fs.bit_count() <= fe.bit_count():
            ds += 1
            fs = ((fs << 1) | (fs >> 1) | (fs << w) | (fs >> w)) & ns
            if fs & ve:
                return ds + de
            vs |= fs
            ns ^= fs
        else:
            de += 1
            fe = ((fe << 1) | (fe >> 1) | (fe << w) | (fe >> w)) & ne
            if fe & vs:
                return de + ds
            ve |= fe
            ne ^= fe
    return -1


def _solve_flat(flat, w, s, e):
    # Bidirectional cell BFS: wins on corridor mazes (long answers, thin
    # frontiers) where bitset shifts pay full-width cost per layer.
    seen_s = bytearray(len(flat))
    seen_e = bytearray(len(flat))
    seen_s[s] = 1
    seen_e[e] = 1
    qs = deque((s,))
    qe = deque((e,))
    ds = de = 0
    while qs and qe:
        if len(qs) <= len(qe):
            ds += 1
            for _ in range(len(qs)):
                x = qs.popleft()
                for nb in (x - 1, x + 1, x - w, x + w):
                    if flat[nb] != 35 and not seen_s[nb]:
                        if seen_e[nb]:
                            return ds + de
                        seen_s[nb] = 1
                        qs.append(nb)
        else:
            de += 1
            for _ in range(len(qe)):
                x = qe.popleft()
                for nb in (x - 1, x + 1, x - w, x + w):
                    if flat[nb] != 35 and not seen_e[nb]:
                        if seen_s[nb]:
                            return ds + de
                        seen_e[nb] = 1
                        qe.append(nb)
    return -1


def _answers(data):
    tok = data.split()
    if not tok:
        return b""
    i = 1
    out = []
    for _ in range(int(tok[0])):
        r = int(tok[i])
        c = int(tok[i + 1])
        i += 2
        w = c + 2
        rows = tok[i:i + r]
        i += r
        total = r * c
        openc = 0
        for line in rows:
            openc += c - line.count(b"#")
        # Corridors: openings under half the grid and a decent size mean
        # frontiers stay thin; flat cell BFS then beats full-width shifts.
        if total >= 2000 and openc * 2 < total:
            flat = bytearray(b"#" * ((r + 2) * w))
            s = e = -1
            for row, line in enumerate(rows):
                base = (row + 1) * w + 1
                flat[base:base + c] = line
                p = line.find(b"S")
                if p >= 0:
                    s = base + p
                p = line.find(b"E")
                if p >= 0:
                    e = base + p
            ans = _solve_flat(flat, w, s, e)
        else:
            padded = bytearray(b"#" * (r * w))
            sbit = ebit = 0
            for row, line in enumerate(rows):
                base = row * w + 1
                padded[base:base + c] = line
                p = line.find(b"S")
                if p >= 0:
                    sbit = 1 << (base + p)
                p = line.find(b"E")
                if p >= 0:
                    ebit = 1 << (base + p)
            ans = _solve_bits(_wall(padded), (1 << (r * w)) - 1, sbit, ebit, w)
        out.append(str(ans).encode())
    return b"\n".join(out) + b"\n"


def main():
    if os.path.isdir("/input"):
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
        if names:
            os.makedirs("/output", exist_ok=True)
            for name in names:
                with open("/input/" + name, "rb") as f:
                    data = f.read()
                with open("/output/" + name[:-3] + ".out", "wb") as f:
                    f.write(_answers(data))
            return
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(_answers(data))


if __name__ == "__main__":
    main()
