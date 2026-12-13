"""Suaviza el cuerpo Mii de Tomodachi Life (body000 / body000f): 1 -> 4 triangulos con teselado Phong.

Los vertices originales NO se mueven. Solo se agregan vertices en el medio de cada arista, curvados
suavemente segun las normales (sin encoger la figura). UV, normal, tangente y huesos se interpolan.
No toca las texturas. Escribe archivos *_lz.bin nuevos; los originales quedan intactos.

Uso: python -B suavizar_cuerpo_mii.py [--alfa 0.6] [--salida carpeta]
"""
import argparse
import struct
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
ORIG = R.parent.parent / 'Respaldo_Modelos_Originales_3DS'
ARCHIVOS = ['body_body000_lz.bin', 'body_body000f_lz.bin']
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]


# ---------------- LZ11 ----------------
def lz11_decomp(data):
    assert data[0] == 0x11
    size = int.from_bytes(data[1:4], 'little'); i = 4
    if not size:
        size = int.from_bytes(data[4:8], 'little'); i = 8
    out = bytearray()
    while len(out) < size:
        flags = data[i]; i += 1
        for bit in range(7, -1, -1):
            if len(out) >= size:
                break
            if not flags & (1 << bit):
                out.append(data[i]); i += 1; continue
            a = data[i]; i += 1; n = a >> 4
            if n == 0:
                b, c = data[i:i + 2]; i += 2; length = ((a & 15) << 4) + (b >> 4) + 17; dist = ((b & 15) << 8) + c + 1
            elif n == 1:
                b, c, d = data[i:i + 3]; i += 3; length = ((a & 15) << 12) + (b << 4) + (c >> 4) + 273; dist = ((c & 15) << 8) + d + 1
            else:
                b = data[i]; i += 1; length = n + 1; dist = ((a & 15) << 8) + b + 1
            for _ in range(min(length, size - len(out))):
                out.append(out[-dist])
    return bytes(out)


def lz11_comp(data):
    n = len(data)
    out = bytearray([0x11]) + n.to_bytes(3, 'little')
    heads = {}
    i = 0
    flags_pos = None; bit = 0
    def new_block():
        nonlocal flags_pos, bit
        flags_pos = len(out); out.append(0); bit = 0
    new_block()
    while i < n:
        if bit == 8:
            new_block()
        best_len, best_dist = 0, 0
        if i + 3 <= n:
            key = data[i:i + 3]
            cands = heads.get(key, ())
            for j in reversed(cands[-24:]):
                dist = i - j
                if dist > 0x1000:
                    break
                l = 3
                lim = min(0x10110, n - i)
                while l < lim and data[j + l] == data[i + l]:
                    l += 1
                if l > best_len:
                    best_len, best_dist = l, dist
                    if l >= 0x120:
                        break
        if best_len >= 3:
            out[flags_pos] |= 0x80 >> bit
            d = best_dist - 1
            if best_len <= 16:
                out += bytes([((best_len - 1) << 4) | (d >> 8), d & 0xFF])
            elif best_len <= 272:
                l = best_len - 17
                out += bytes([l >> 4, ((l & 15) << 4) | (d >> 8), d & 0xFF])
            else:
                l = best_len - 273
                out += bytes([0x10 | (l >> 12), (l >> 4) & 0xFF, ((l & 15) << 4) | (d >> 8), d & 0xFF])
            step = best_len
        else:
            out.append(data[i]); step = 1
        for k in range(i, min(i + step, n - 2)):
            heads.setdefault(data[k:k + 3], []).append(k)
        i += step; bit += 1
    return bytes(out)


# ---------------- CGFX ----------------
def ptr(d, field):
    return field + u32(d, field)


class Malla:
    pass


def leer(d):
    shape = None
    for s in [i for i in range(len(d) - 4) if d[i:i + 4] == b'SOBJ']:
        try:
            nf, nv = u32(d, s + 0x28), u32(d, s + 0x34)
        except Exception:
            continue
        if 1 <= nf <= 16 and nv == 1:
            shape = s; break
    assert shape is not None, 'no encontre la malla'
    m = Malla(); m.shape = shape
    arr = ptr(d, shape + 0x2C)
    m.caras = []
    for k in range(u32(d, shape + 0x28)):
        fa = ptr(d, arr + 4 * k)
        # buscar formato de indices dentro de la cara
        p = None
        for q in range(fa, fa + 0x90, 4):
            if u32(d, q) in (0x1401, 0x1403) and u32(d, q + 4) == 0x100:
                p = q; break
        assert p, 'sin formato de indices'
        fmt, ln, off = u32(d, p), u32(d, p + 8), ptr(d, p + 12)
        dt = np.uint8 if fmt == 0x1401 else np.uint16
        idx = np.frombuffer(d, dt, ln // np.dtype(dt).itemsize, off).astype(np.int64)
        m.caras.append({'campo': p, 'fmt': fmt, 'idx': idx})
    varr = ptr(d, shape + 0x38)
    vb = ptr(d, varr)
    m.vb = vb
    assert u32(d, vb) == 0x40000002, 'el buffer no es intercalado'
    m.vlen, m.vdata_campo = u32(d, vb + 0x14), vb + 0x18
    m.stride, nattr = u32(d, vb + 0x24), u32(d, vb + 0x28)
    m.attrs = {}
    lista = ptr(d, vb + 0x2C)
    for a in range(nattr):
        desc = ptr(d, lista + 4 * a)
        name, fmt, comps, scale, off = u32(d, desc + 4), u32(d, desc + 0x24), u32(d, desc + 0x28), struct.unpack_from('<f', d, desc + 0x2C)[0], u32(d, desc + 0x30)
        m.attrs[name] = (fmt, comps, scale, off)
    m.vdata = ptr(d, vb + 0x18)
    m.n = m.vlen // m.stride
    assert m.n * m.stride == m.vlen
    return m


def leer_attr(d, m, name):
    fmt, comps, scale, off = m.attrs[name]
    dt = {0x1406: '<f4', 0x1401: 'u1', 0x1400: 'i1', 0x1403: '<u2', 0x1402: '<i2'}[fmt]
    out = np.zeros((m.n, comps), np.float64)
    for i in range(m.n):
        out[i] = np.frombuffer(d, dt, comps, m.vdata + i * m.stride + off)
    return out * (1.0 if fmt == 0x1406 else scale)


def normalizar(v):
    l = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(l == 0, 1, l)


def suavizar(d, alfa):
    m = leer(d)
    raw = np.frombuffer(d, np.uint8, m.vlen, m.vdata).reshape(m.n, m.stride)
    pos = leer_attr(d, m, 0); nor = leer_attr(d, m, 1)
    # grupos soldados por posicion (para que las costuras no se abran)
    claves = [tuple(np.round(p * 1e4).astype(np.int64)) for p in pos]
    grupo = {}
    for i, k in enumerate(claves):
        grupo.setdefault(k, []).append(i)
    wn = np.zeros_like(nor); duro = np.zeros(m.n, bool)
    for k, ids in grupo.items():
        s = normalizar(nor[ids].sum(0))
        wn[ids] = s
        if len(ids) > 1 and (nor[ids] @ s).min() < 0.8:
            duro[ids] = True
    nuevos = []  # filas crudas
    cache = {}
    def combinar(a, b):
        fa, fb = raw[a].astype(np.int64), raw[b].astype(np.int64)
        fila = raw[a].copy()
        for name, (fmt, comps, scale, off) in m.attrs.items():
            sz = {0x1406: 4, 0x1401: 1, 0x1400: 1, 0x1403: 2, 0x1402: 2}[fmt]
            if name in (7, 8):
                continue
            if fmt != 0x1406:
                raise SystemExit('atributo %d no soportado' % name)
            va = np.frombuffer(raw[a].tobytes(), '<f4', comps, off).astype(np.float64)
            vb_ = np.frombuffer(raw[b].tobytes(), '<f4', comps, off).astype(np.float64)
            v = (va + vb_) / 2
            if name == 0:
                if not (duro[a] or duro[b]) and wn[a] @ wn[b] > 0.5:
                    mid = v
                    pa, pb = pos[a], pos[b]
                    proj_a = mid - np.dot(mid - pa, wn[a]) * wn[a]
                    proj_b = mid - np.dot(mid - pb, wn[b]) * wn[b]
                    v = mid + alfa * ((proj_a + proj_b) / 2 - mid)
            elif name in (1, 2):
                v = normalizar(v)
            fila[off:off + comps * 4] = np.frombuffer(v.astype('<f4').tobytes(), np.uint8)
        # huesos: indices (7) y pesos (8)
        if 7 in m.attrs and 8 in m.attrs:
            (fi, ci, si, oi), (fw, cw, sw, ow) = m.attrs[7], m.attrs[8]
            infl = {}
            for src in (a, b):
                for c in range(ci):
                    w = int(raw[src][ow + c])
                    if w:
                        infl[int(raw[src][oi + c])] = infl.get(int(raw[src][oi + c]), 0) + w / 2
            top = sorted(infl.items(), key=lambda t: -t[1])[:ci]
            tot = sum(w for _, w in top) or 1
            pesos = [int(round(w * 100 / tot)) for _, w in top]
            pesos[0] += 100 - sum(pesos)
            for c in range(ci):
                fila[oi + c] = top[c][0] if c < len(top) else 0
                fila[ow + c] = pesos[c] if c < len(top) else 0
        return fila
    def influencias(i):
        if not (7 in m.attrs and 8 in m.attrs):
            return {}
        (fi, ci_, si, oi), (fw, cw, sw, ow) = m.attrs[7], m.attrs[8]
        return {int(raw[i][oi + c]): int(raw[i][ow + c]) for c in range(ci_) if raw[i][ow + c]}
    def rigida(a, b):
        ia, ib = influencias(a), influencias(b)
        return set(ia) == set(ib) and all(abs(ia[k] - ib[k]) <= 3 for k in ia)
    base = m.n
    nuevas_caras = []
    for ci, cara in enumerate(m.caras):
        idx = cara['idx'].reshape(-1, 3); salida = []
        def medio(a, b):
            k = (ci, min(a, b), max(a, b))
            if k not in cache:
                cache[k] = base + len(nuevos); nuevos.append(combinar(a, b))
            return cache[k]
        for a, b, c in idx:
            # solo se parte una arista si sus dos extremos siguen los mismos huesos con el mismo peso
            # (tramo rigido). Las aristas que cruzan una articulacion (hombro, codo...) no se tocan:
            # mezclar pesos al 50% ahi dobla la malla hacia adentro al animar.
            v = [a, b, c]
            sp = [rigida(v[0], v[1]), rigida(v[1], v[2]), rigida(v[2], v[0])]
            n = sum(sp)
            if n == 0:
                salida.append((a, b, c)); continue
            if n == 3:
                ab, bc, ca = medio(a, b), medio(b, c), medio(c, a)
                salida += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]; continue
            for r in range(3):                      # giro ciclico (conserva el sentido del triangulo)
                x, y, z = v[r], v[(r + 1) % 3], v[(r + 2) % 3]
                s0, s1, s2 = sp[r], sp[(r + 1) % 3], sp[(r + 2) % 3]
                if n == 1 and s0:
                    mm = medio(x, y); salida += [(x, mm, z), (mm, y, z)]; break
                if n == 2 and s0 and s1:
                    m0, m1 = medio(x, y), medio(y, z)
                    salida += [(m0, y, m1), (x, m0, m1), (x, m1, z)]; break
        nuevas_caras.append(np.array(salida, np.int64).reshape(-1))
    total = base + len(nuevos)
    assert total < 65535
    vbuf = np.vstack([raw, np.array(nuevos, np.uint8)]).tobytes()
    out = bytearray(d)
    def alinear():
        while len(out) % 16:
            out.append(0)
    alinear(); nuevo_v = len(out); out += vbuf
    struct.pack_into('<I', out, m.vb + 0x14, len(vbuf))
    struct.pack_into('<I', out, m.vdata_campo, nuevo_v - m.vdata_campo)
    for cara, idx in zip(m.caras, nuevas_caras):
        alinear(); pos_i = len(out); raw_i = idx.astype('<u2').tobytes(); out += raw_i
        p = cara['campo']
        struct.pack_into('<I', out, p, 0x1403)
        struct.pack_into('<I', out, p + 8, len(raw_i))
        struct.pack_into('<I', out, p + 12, pos_i - (p + 12))
    alinear()
    struct.pack_into('<I', out, 0x0C, len(out))
    # el contenido nuevo debe quedar DENTRO de la seccion IMAG (datos crudos: indices, vertices, texturas),
    # que el juego carga como un bloque; fuera de ella el juego leeria basura
    imag = bytes(out).find(b'IMAG')
    assert imag > 0 and imag + u32(d, imag + 4) == len(d), 'IMAG no llega al final del archivo'
    struct.pack_into('<I', out, imag + 4, len(out) - imag)
    return bytes(out), (m.n, total, sum(len(c['idx']) // 3 for c in m.caras), sum(len(i) // 3 for i in nuevas_caras))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--alfa', type=float, default=0.6)
    ap.add_argument('--niveles', type=int, default=2)
    ap.add_argument('--salida', default=str(R / 'temporal/cuerpo-suave'))
    a = ap.parse_args()
    dest = Path(a.salida); dest.mkdir(parents=True, exist_ok=True)
    for nombre in ARCHIVOS:
        d = lz11_decomp((ORIG / nombre).read_bytes())
        nuevo, v0, t0 = d, None, None
        for _ in range(a.niveles):
            nuevo, (va, v1, ta, t1) = suavizar(nuevo, a.alfa)
            v0 = va if v0 is None else v0; t0 = ta if t0 is None else t0
        (dest / nombre.replace('_lz.bin', '.raw')).write_bytes(nuevo)
        comp = lz11_comp(nuevo)
        assert lz11_decomp(comp) == nuevo, 'la compresion no es reversible'
        (dest / nombre).write_bytes(comp)
        print('%s: vertices %d -> %d, triangulos %d -> %d, archivo %d B (descomprimido %d B)' % (nombre, v0, v1, t0, t1, len(comp), len(nuevo)))


if __name__ == '__main__':
    sys.exit(main())
