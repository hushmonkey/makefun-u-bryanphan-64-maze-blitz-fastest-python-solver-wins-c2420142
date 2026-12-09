import os
import sys

_T = bytes(1 if i == 35 else 0 for i in range(256))


def _wall(padded):
    # translate: '#' -> 1, else 0 (one byte per cell). int.from_bytes puts
    # cell i's bit at position 8*i; bin()[::-1][::8] picks every 8th bit,
    # giving cell 0 first, so int(..., 2) on the reversed string packs it.
    sp = int.from_bytes(bytes(padded).translate(_T), "little")
    s = bin(sp)[2:][::-1][::8]
    return int(s[::-1], 2) if s else 0


def _solve(wall, full, sbit, ebit, w):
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
        padded = bytearray(b"#" * (r * w))
        sbit = ebit = 0
        for row in range(r):
            line = tok[i]
            i += 1
            base = row * w + 1
            padded[base:base + c] = line
            p = line.find(b"S")
            if p >= 0:
                sbit = 1 << (base + p)
            p = line.find(b"E")
            if p >= 0:
                ebit = 1 << (base + p)
        out.append(str(_solve(_wall(padded), (1 << (r * w)) - 1, sbit, ebit, w)).encode())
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
