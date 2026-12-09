import os
import sys

# '#' -> '1', everything else -> '0'. int(ascii, 2) packs cell 0 at the MSB;
# the reversed layout is graph-isomorphic, so BFS results are unchanged.
_T = bytes(49 if i == 35 else 48 for i in range(256))


def _wall(padded):
    return int(bytes(padded).translate(_T), 2)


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
    # Bidirectional cell BFS with list queues (head index): wins on corridor
    # mazes (long answers, thin frontiers) where bitset shifts pay full-width
    # cost per layer, e.g. a serpentine path through an open-width grid.
    ss = bytearray(len(flat))
    se = bytearray(len(flat))
    ss[s] = 1
    se[e] = 1
    qs = [s]
    qe = [e]
    hs = he = 0
    ds = de = 0
    while hs < len(qs) and he < len(qe):
        if len(qs) - hs <= len(qe) - he:
            ds += 1
            end = len(qs)
            while hs < end:
                x = qs[hs]
                hs += 1
                nb = x - 1
                if not ss[nb] and flat[nb] != 35:
                    if se[nb]:
                        return ds + de
                    ss[nb] = 1
                    qs.append(nb)
                nb = x + 1
                if not ss[nb] and flat[nb] != 35:
                    if se[nb]:
                        return ds + de
                    ss[nb] = 1
                    qs.append(nb)
                nb = x - w
                if not ss[nb] and flat[nb] != 35:
                    if se[nb]:
                        return ds + de
                    ss[nb] = 1
                    qs.append(nb)
                nb = x + w
                if not ss[nb] and flat[nb] != 35:
                    if se[nb]:
                        return ds + de
                    ss[nb] = 1
                    qs.append(nb)
        else:
            de += 1
            end = len(qe)
            while he < end:
                x = qe[he]
                he += 1
                nb = x - 1
                if not se[nb] and flat[nb] != 35:
                    if ss[nb]:
                        return de + ds
                    se[nb] = 1
                    qe.append(nb)
                nb = x + 1
                if not se[nb] and flat[nb] != 35:
                    if ss[nb]:
                        return de + ds
                    se[nb] = 1
                    qe.append(nb)
                nb = x - w
                if not se[nb] and flat[nb] != 35:
                    if ss[nb]:
                        return de + ds
                    se[nb] = 1
                    qe.append(nb)
                nb = x + w
                if not se[nb] and flat[nb] != 35:
                    if ss[nb]:
                        return de + ds
                    se[nb] = 1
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
        # Corridors: openings under half the grid mean frontiers stay thin;
        # flat cell BFS then beats full-width shifts by a wide margin.
        if openc * 2 < total:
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
            sidx = eidx = -1
            for row, line in enumerate(rows):
                base = row * w + 1
                padded[base:base + c] = line
                p = line.find(b"S")
                if p >= 0:
                    sidx = base + p
                p = line.find(b"E")
                if p >= 0:
                    eidx = base + p
            n = r * w
            ans = _solve_bits(_wall(padded), (1 << n) - 1,
                              1 << (n - 1 - sidx), 1 << (n - 1 - eidx), w)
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
