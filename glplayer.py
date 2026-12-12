#!/usr/bin/env python3
"""GL Player - viewer for DOS GRASP .GL animation files.

Needs only Python 3 and Tk (both present on Omarchy). No installation.
Run it from a directory containing .GL files:

    python3 /path/to/glplayer.py          (or ./glplayer.py)

Menu:   Up/Down (PgUp/PgDn/Home/End) select, ENTER plays, ESC quits.
Player: any key answers the animation's WAITKEY, ESC returns to the menu.
"""
import math
import os
import random
import re
import struct
import base64
import sys
import time
import zlib
import tkinter as tk
import tkinter.font as tkfont

# --------------------------------------------------------------------------
# Palettes and video modes
# --------------------------------------------------------------------------
EGA16 = [(0, 0, 0), (0, 0, 170), (0, 170, 0), (0, 170, 170), (170, 0, 0),
         (170, 0, 170), (170, 85, 0), (170, 170, 170), (85, 85, 85),
         (85, 85, 255), (85, 255, 85), (85, 255, 255), (255, 85, 85),
         (255, 85, 255), (255, 255, 85), (255, 255, 255)]

# GRASP / Pictor video mode letters -> (width, height, colours)
MODES = {'a': (320, 200, 4), 'b': (320, 200, 16), 'c': (640, 200, 2),
         'd': (640, 200, 16), 'e': (640, 350, 2), 'f': (640, 350, 4),
         'g': (640, 350, 16), 'h': (720, 348, 2), 'i': (320, 200, 16),
         'j': (320, 200, 16), 'k': (640, 400, 2), 'l': (320, 200, 256),
         'm': (640, 480, 16), 'n': (720, 348, 16), 'o': (640, 480, 2),
         'p': (800, 600, 2), 'q': (800, 600, 16), 'r': (640, 400, 256),
         's': (640, 480, 256), 't': (800, 600, 256), 'u': (1024, 768, 2),
         'v': (1024, 768, 16), 'w': (360, 480, 256), 'x': (1024, 768, 256)}


# GRASP 1.x MODE palettes 0-5 (CGA colours 1-3, as EGA16 indices)
GRASP_CGA = [(3, 5, 7), (2, 4, 6), (3, 4, 7), (11, 13, 15), (10, 12, 14),
             (11, 12, 15)]

# Text modes: VIDEO 0 = 40x25, 1 = 80x25 colour, 2 = 80x25 mono. The screen
# is kept as character/attribute bytes (2 per column), as GRASP addresses it.
TEXT_MODES = {'0': 40, '1': 80, '2': 80}

# IBM PC (code page 437) 8x8 character set, zlib + base64
CP437_8X8 = (
    'eNpNVb1rI0cUfziwUbHIIqQYsIiPYFIPlyBvMchgXB7p0iTNcIJJiiWIK8wWm7F8RbjiCCHF'
    'gSFclyZ/wDWJYTnB4mJRKURkgiq7CUaVT8Uym9+bWZ3vrVZv35s373veEAWw53+cX16cW9ss'
    'm+ltY1PnXJ70qJfkHid54ty8lzDt8l6CLZL3Nc3tFPINKXN8bBQ104vLy4tps/vx7k9VVWXK'
    'GKOEFUdfHkk5Xq/ORmej0fc3hViq21u1FJPVxm1WE9rpDt2wu0NCWSGsEoaBDJ0tl9/tAdRx'
    'dnDw2bHyvlrr5SDWeHkhiP9AE4nYxYK90057D4uicEAHpjEHwNgAb9lxL74FoRRroTRNPX1y'
    '4vCckMyLLN5AUVkJaUpK0uT0ujqlsdRhn9RaS0F4hWBelbmsYvuylrJVHoTr98awEMWQLiaU'
    'l7P5TZmTHEtATVkVJ7oIOK4y6n+VVi6OqS42MdNY3CCtVMesQEOu4h/jPBbjoNwbxh/sshX2'
    'j82zA/jmjaxfQJDy56/fvJ5kJKGgriqqjcmNqVFO5A313KSoQ7oh9/Zqc/XWBVwUfn1mhlSW'
    'pcNLigsgFHWjKELFka7FelGVtEZ69FNHz8u7+Rxy5c39v7OS84hdacL2TK7Xnp6nKkJwG96X'
    'lysVIS/2W6+Y7QByj1P0I9B8jloxha3k2wxy7iWig5+K0ykVcfBxtEMqZlDo57R8qDq5RG6b'
    'IItz1HWlEb65Bp2XBez1wa3AJ0RstaL+QFrp83vKGd9oL2/QOQl3IMXeUppobdIsNZ7LfDSG'
    'QwKAr7086+d4PJ3rVauvy7RGPoiGWkVYZ3ODPu9v/fCRAof4gdMQkuejAewT8dhSV4ixEF1/'
    'LjgvTIBFT397GcLlRJTO19GoODG831iKOiFOYUhFp0NiNESdH/UC7nwaMPunh3HCcj9C3rT5'
    'gZzHps2H8B8W/EAbgYlgWTrgKLY615yf/z6xv97REO1eVTNvn/vII2DdC1h4R4egjcemjXvU'
    'H4xGyFOIA3JCaY2OQL1y+Qh2DQ8MIdaLRT2DfiTDcj4Qr48n6gT/OH7eH3WC/mdfExeYHj+5'
    'efPPrPRdkhOfT38KeQrihOETBwzHggFHk2gymfz9c18OgX959cUwYjmZZWicQbpIBxDDf7qg'
    'z1+E55s/w/PXXXjEB7DZInwMAPd4ffMGvOXfR7zQAi+39H2E+ccfPAaDntACrV6xH/iiaU9C'
    's+Vz4zC9Xd+y94Mfh8HUoTzy245kYLyjoKihd+36ofenYb5fB9+bC/SgtduwYf/RxnAU7O57'
    'B4m8XW+oXWc571brWBsWsd9NC+GOapp1C7stbNdw7q6vrk9RzwUmD66KsmDg9OEqMIRLBAOF'
    'M2evKl/miuUmWMcY6GPu2anF3MNpcjzPcj+g7qgvRR7kzXKJ4/5RZJdLqwuF4V7gfHD/AMJY'
    'rrfXRY353Md0rnGvrDCZauru7T00wmIx9kI8f579zj/YTZP3l8oHuNvpvLj6IRFZGm60DNdK'
    'HuYc4GEA/g8bypF2')
_CHARSET = []


def charset():
    if not _CHARSET:
        _CHARSET.append(zlib.decompress(base64.b64decode(CP437_8X8)))
    return _CHARSET[0]


def pad256(pal):
    pal = list(pal)[:256]
    return pal + [(0, 0, 0)] * (256 - len(pal))


def ega64(v):
    """EGA 6-bit rgbRGB colour value -> RGB."""
    r = ((v >> 2) & 1) * 170 + ((v >> 5) & 1) * 85
    g = ((v >> 1) & 1) * 170 + ((v >> 4) & 1) * 85
    b = (v & 1) * 170 + ((v >> 3) & 1) * 85
    return (r, g, b)


def default_palette(ncolors):
    if ncolors == 2:
        base = [(0, 0, 0), (255, 255, 255)]
    elif ncolors == 4:
        base = [(0, 0, 0), (85, 255, 255), (255, 85, 255), (255, 255, 255)]
    else:
        base = list(EGA16)
        if ncolors > 16:
            base += [(v, v, v) for v in range(0, 256, 17)]
            steps = (0, 51, 102, 153, 204, 255)
            base += [(r, g, b) for r in steps for g in steps for b in steps]
    return pad256(base)


def cga_palette(p, bg):
    """CGA palette byte (bit 0: cyan/magenta/white, bit 1: bright)."""
    cols = (3, 5, 7) if p & 1 else (2, 4, 6)
    if p & 2:
        cols = tuple(c + 8 for c in cols)   # bright: brown becomes yellow
    return [EGA16[bg & 15]] + [EGA16[c] for c in cols]


# --------------------------------------------------------------------------
# Image decoding (Pictor/PC Paint .PIC, .CLP, BSAVE) and fonts
# --------------------------------------------------------------------------
class Img:
    def __init__(self, w, h, pix, pal=None, xoff=0, yoff=0, mode=None):
        self.w, self.h, self.pix = w, h, pix
        self.pal, self.xoff, self.yoff, self.mode = pal, xoff, yoff, mode


_EXPAND = {}


def expand_table(bpp):
    """byte -> bytes of pixel values (MSB first) for 1/2/4/8 bpp."""
    if bpp not in _EXPAND:
        per = 8 // bpp
        mask = (1 << bpp) - 1
        _EXPAND[bpp] = [bytes((b >> (8 - bpp * (i + 1))) & mask
                              for i in range(per)) for b in range(256)]
    return _EXPAND[bpp]


def planes_to_pixels(stream, w, h, bpp, planes, bottom_up=True):
    if bpp not in (1, 2, 4, 8):
        bpp = 8
    stride = (w * bpp + 7) // 8
    psize = stride * h
    need = psize * planes
    if len(stream) < need:
        stream = bytes(stream) + bytes(need - len(stream))
    tab = expand_table(bpp)
    rowpix = stride * (8 // bpp)
    total = 0
    n = w * h
    for p in range(planes):
        chunk = stream[p * psize:(p + 1) * psize]
        exp = chunk if bpp == 8 else b''.join([tab[b] for b in chunk])
        rows = [exp[r * rowpix:r * rowpix + w] for r in range(h)]
        if bottom_up:
            rows.reverse()
        plane = b''.join(rows)
        if planes == 1:
            return bytearray(plane)
        total |= int.from_bytes(plane, 'big') << p
    return bytearray(total.to_bytes(n, 'big'))


def rle_blocks(d, pos, nblocks):
    out = bytearray()
    for _ in range(nblocks):
        if pos + 5 > len(d):
            break
        bsize, ulen, marker = struct.unpack_from('<HHB', d, pos)
        end = min(len(d), pos + bsize)
        out += rle_run(d, pos + 5, end, marker, ulen, wide=True)
        if bsize < 5:
            break
        pos += bsize
    return out


def rle_run(d, i, end, marker, limit=None, wide=True):
    blk = bytearray()
    m = bytes([marker])
    while i < end and (limit is None or len(blk) < limit):
        j = d.find(m, i, end)
        if j < 0:
            blk += d[i:end]
            break
        blk += d[i:j]
        i = j + 1
        if i >= end:
            break
        n = d[i]
        i += 1
        if n == 0 and wide:
            if i + 2 > end:
                break
            n = d[i] | (d[i + 1] << 8)
            i += 2
        if i >= end:
            break
        blk += bytes([d[i]]) * n
        i += 1
    return blk


def make_palette(edesc, edata, ncolors):
    if edesc == 1 and edata:
        if ncolors == 2:
            return [(0, 0, 0), EGA16[edata[0] & 15]]
        return cga_palette(edata[0], edata[1] if len(edata) > 1 else 0)
    if edesc == 2 and len(edata) >= 2:
        return [EGA16[v & 15] for v in edata[:16]]
    if edesc == 3 and len(edata) >= 2:
        return [ega64(v & 63) for v in edata[:16]]
    if edesc == 4 and len(edata) >= 3:
        cnt = len(edata) // 3
        vals = edata[:cnt * 3]
        six = max(vals) <= 63
        pal = []
        for i in range(cnt):
            r, g, b = vals[i * 3:i * 3 + 3]
            if six:
                r, g, b = r * 255 // 63, g * 255 // 63, b * 255 // 63
            pal.append((r, g, b))
        return pal
    return None


def decode_gif(d):
    """Minimal GIF87a/89a decoder: first image, global or local palette."""
    if d[:4] != b'GIF8':
        raise ValueError('not a GIF')
    sw, sh, flags, bg, _ = struct.unpack_from('<HHBBB', d, 6)
    pos = 13
    pal = None
    if flags & 0x80:
        n = 2 << (flags & 7)
        pal = [tuple(d[pos + i * 3:pos + i * 3 + 3]) for i in range(n)]
        pos += n * 3
    canvas = bytearray([bg]) * (sw * sh)
    while pos < len(d):
        b = d[pos]
        pos += 1
        if b == 0x21:                      # extension: skip sub-blocks
            pos += 1
            while pos < len(d) and d[pos]:
                pos += d[pos] + 1
            pos += 1
        elif b == 0x2C:                    # image descriptor
            ix, iy, iw, ih, iflags = struct.unpack_from('<HHHHB', d, pos)
            pos += 9
            if iflags & 0x80:
                n = 2 << (iflags & 7)
                pal = [tuple(d[pos + i * 3:pos + i * 3 + 3]) for i in range(n)]
                pos += n * 3
            minsize = d[pos]
            pos += 1
            data = bytearray()
            while pos < len(d) and d[pos]:
                data += d[pos + 1:pos + 1 + d[pos]]
                pos += d[pos] + 1
            pix = gif_lzw(data, minsize, iw * ih)
            rows = list(range(ih))
            if iflags & 0x40:              # interlaced row order
                rows = (list(range(0, ih, 8)) + list(range(4, ih, 8)) +
                        list(range(2, ih, 4)) + list(range(1, ih, 2)))
            for i, ry in enumerate(rows):
                y = iy + ry
                if y >= sh:
                    continue
                row = pix[i * iw:(i + 1) * iw]
                cw = min(iw, sw - ix)
                if cw > 0:
                    canvas[y * sw + ix:y * sw + ix + cw] = row[:cw]
            break
        else:
            break
    mode = None
    for m, (w, h, nc) in MODES.items():
        if (w, h) == (sw, sh) and (nc == 256 or len(pal or ()) <= nc):
            mode = m
            break
    return Img(sw, sh, canvas, pal, 0, 0, mode)


def gif_lzw(data, minsize, npix):
    clear = 1 << minsize
    eoi = clear + 1
    out = bytearray()
    table = [bytes([i]) for i in range(clear)] + [b'', b'']
    size = minsize + 1
    prev = None
    bitpos, nbits = 0, len(data) * 8
    acc = int.from_bytes(data, 'little')
    while bitpos + size <= nbits and len(out) < npix:
        code = (acc >> bitpos) & ((1 << size) - 1)
        bitpos += size
        if code == clear:
            table = table[:clear + 2]
            size = minsize + 1
            prev = None
            continue
        if code == eoi:
            break
        if code < len(table):
            entry = table[code]
            if prev is not None:
                table.append(prev + entry[:1])
        elif prev is not None:
            entry = prev + prev[:1]
            table.append(entry)
        else:
            break
        out += entry
        prev = entry
        if len(table) == (1 << size) and size < 12:
            size += 1
    if len(out) < npix:
        out += bytes(npix - len(out))
    return out[:npix]


def decode_pic(d, mode_hint=None):
    if d[:4] == b'GIF8':
        return decode_gif(d)
    if len(d) >= 2 and d[0] == 0xFD:
        return decode_bsave(d, mode_hint)
    if len(d) < 13 or d[0:2] != b'\x34\x12':
        raise ValueError('not a PIC file')
    w, h, xo, yo, bits, emark = struct.unpack_from('<HHHHBB', d, 2)
    mode, edesc, edata = None, 0, b''
    if emark == 0xFF:
        mode = chr(d[12]).lower()
        edesc, esize = struct.unpack_from('<HH', d, 13)
        edata = d[17:17 + esize]
        pos = 17 + esize
    else:
        pos = 11
    bpp = (bits & 15) or 1
    planes = (bits >> 4) + 1
    nblk = struct.unpack_from('<H', d, pos)[0] if pos + 2 <= len(d) else 0
    pos += 2
    stream = rle_blocks(d, pos, nblk) if nblk else d[pos:]
    pix = planes_to_pixels(stream, w, h, bpp, planes)
    pal = make_palette(edesc, edata, 1 << min(8, bpp * planes))
    if mode not in MODES:
        mode = None
    return Img(w, h, pix, pal, xo, yo, mode)


def decode_bsave(d, mode_hint):
    """CGA screen memory dump (BSAVE): 7-byte header, interlaced rows."""
    mem = d[7:7 + 16384]
    mem = mem + bytes(16384 - len(mem))
    hires = mode_hint in ('c',)
    bpp = 1 if hires else 2
    w = 640 if hires else 320
    rows = []
    for y in range(200):
        base = (y & 1) * 8192 + (y >> 1) * 80
        rows.append(mem[base:base + 80])
    pix = planes_to_pixels(b''.join(rows), w, 200, bpp, 1, bottom_up=False)
    return Img(w, 200, pix, None, 0, 0, 'c' if hires else 'a')


def decode_clp(d, mode_hint=None):
    if len(d) > 11 and d[0:2] == b'\x34\x12' and d[11] == 0xFF:
        return decode_pic(d, mode_hint)
    if len(d) < 11:
        raise ValueError('bad CLP')
    size, w, h, xo, yo, bits = struct.unpack_from('<HHHHHB', d, 0)
    end = min(len(d), size) if size > 11 else len(d)
    if bits == 0xFF:
        real, marker = d[11], d[12]
        data = rle_run(d, 13, end, marker, None, wide=True)
    else:
        real = bits
        data = d[11:end]
    bpp = (real & 15) or 1
    planes = (real >> 4) + 1
    pix = planes_to_pixels(data, w, h, bpp, planes)
    return Img(w, h, pix, None, xo, yo)


class Font:
    def __init__(self, d):
        _, n, first, w, h, size = struct.unpack_from('<HBBBBB', d, 0)
        self.n = n or 256
        self.first, self.w, self.h = first, max(1, w), max(1, h)
        self.bpr = (self.w + 7) // 8
        self.size = size or self.bpr * self.h
        self.data = d[7:]
        self.ext = {}
        # GRASP defaults: gap = width/10 + 1, space = width of 'n' - gap
        self.gap = self.w // 10 + 1
        lo, hi = self.extent(ord('n'))
        self.space = max(1, hi - lo - self.gap)

    def extent(self, ch):
        """(first, last + 1) inked column of a glyph: GRASP fonts are
        proportional, each character drawn and advanced by its inked width."""
        if ch not in self.ext:
            g, lo, hi = self.glyph(ch), 0, 0
            if g is not None:
                cols = [c for c in range(self.w)
                        if any(g[r * self.bpr + (c >> 3)] & (0x80 >> (c & 7))
                               for r in range(self.h))]
                if cols:
                    lo, hi = cols[0], cols[-1] + 1
            self.ext[ch] = (lo, hi)
        return self.ext[ch]

    def glyph(self, ch):
        i = ch - self.first
        if i < 0 or i >= self.n:
            return None
        g = self.data[i * self.size:(i + 1) * self.size]
        return g if len(g) >= self.bpr * self.h else None


# --------------------------------------------------------------------------
# GL archive + script parser
# --------------------------------------------------------------------------
def load_gl(path):
    d = open(path, 'rb').read()
    dsize = struct.unpack_from('<H', d, 0)[0]
    files, order = {}, []
    for e in range(dsize // 17):
        p = 2 + e * 17
        if p + 17 > len(d):
            break
        off = struct.unpack_from('<I', d, p)[0]
        if off == 0:
            break
        name = d[p + 4:p + 17].split(b'\0')[0].decode('latin-1').strip().lower()
        if off + 4 > len(d) or not name:
            continue
        ln = struct.unpack_from('<I', d, off)[0]
        files[name] = d[off + 4:off + 4 + ln]
        order.append(name)
    return files, order


def split_args(s):
    args, cur, q = [], '', False
    for ch in s:
        if ch == '"':
            q = not q
            cur += ch
        elif ch == ',' and not q:
            args.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip() or args:
        args.append(cur.strip())
    return args


# Commands whose arguments may hold free text, so spaces are not separators.
TEXT_CMDS = {'text', 'set'}


def split_old_args(args):
    """GRASP 1.x ("OLDGRASP") scripts separate arguments with spaces as well
    as commas (PLOAD BULLY 1): split unquoted fields on whitespace too."""
    out = []
    for a in args:
        if '"' not in a and len(a.split()) > 1:
            out += a.split()
        else:
            out.append(a)
    return out


def strip_comment(line):
    q = False
    for i, ch in enumerate(line):
        if ch == '"':
            q = not q
        elif ch == ';' and not q:
            return line[:i]
    return line


LABEL_RE = re.compile(r'^([^\s,";]+):(.*)$')
CMD_RE = re.compile(r'^([A-Za-z_][\w]*)[\s,]*(.*)$')


def parse_script(text):
    prog, labels = [], {}
    text = text.split('\x1a')[0]
    for line in text.splitlines():
        line = strip_comment(line).strip()
        if not line:
            continue
        m = LABEL_RE.match(line)
        if m:
            labels[m.group(1).lower()] = len(prog)
            line = m.group(2).strip()
            if not line:
                continue
        m = CMD_RE.match(line)
        if not m:
            continue
        cmd, args = m.group(1).lower(), split_args(m.group(2))
        if cmd not in TEXT_CMDS:
            args = split_old_args(args)
        prog.append((cmd, args))
    return prog, labels


# --------------------------------------------------------------------------
# Fades: each fade is an ordering of the pixels of the region
# --------------------------------------------------------------------------
_FADE_CACHE = {}


def fade_key(n, W, H):
    cx, cy = W / 2.0, H / 2.0
    hw, hh, qh = max(1, W // 2), max(1, H // 2), max(1, H // 4)
    rnd = random.Random(n * 7919 + W * 31 + H)
    keys = {
        1: lambda x, y: x,
        2: lambda x, y: -x,
        3: lambda x, y: -abs(x - cx),
        4: lambda x, y: abs(x - cx),
        5: lambda x, y: (x & 1) * W + x,
        6: lambda x, y: x % hw,
        7: lambda x, y: (x % 4) * W + x,
        8: lambda x, y: ((x // 8) & 1) * W + x,
        9: lambda x, y: y,
        10: lambda x, y: -y,
        11: lambda x, y: -abs(y - cy),
        12: lambda x, y: abs(y - cy),
        13: lambda x, y: (y & 1) * H + y,
        14: lambda x, y: y % hh,
        15: lambda x, y: y % qh,
        16: lambda x, y: x if (y // 16) & 1 == 0 else W - 1 - x,
        17: lambda x, y: y if (x // 16) & 1 == 0 else H - 1 - y,
        18: lambda x, y: y % 8,
        19: lambda x, y: y * W + x,
        20: lambda x, y: rnd.random(),
        21: lambda x, y: x + y,
        22: lambda x, y: -max(abs(x - cx) / W, abs(y - cy) / H),
        23: lambda x, y: max(abs(x - cx) / W, abs(y - cy) / H),
        24: lambda x, y: math.atan2(x - cx, cy - y) % (2 * math.pi),
        25: lambda x, y: -abs((x + y) - (W + H) / 2.0),
    }
    return keys[n]


def fade_order(n, W, H):
    k = (n, W, H)
    if k not in _FADE_CACHE:
        f = fade_key(n, W, H)
        keys = [f(x, y) for y in range(H) for x in range(W)]
        order = sorted(range(W * H), key=keys.__getitem__)
        if len(_FADE_CACHE) > 24:
            _FADE_CACHE.clear()
        _FADE_CACHE[k] = order
    return _FADE_CACHE[k]


# --------------------------------------------------------------------------
# Screen + GRASP interpreter (a generator yielding wait requests)
# --------------------------------------------------------------------------
class Screen:
    def __init__(self, mode):
        self.set_mode(mode)

    def set_mode(self, mode):
        self.text = mode in TEXT_MODES
        if self.text:
            self.mode = mode
            self.w, self.h, self.ncolors = TEXT_MODES[mode] * 2, 25, 16
            self.fb = bytearray(b' \x07' * (self.w // 2 * self.h))
        else:
            if mode not in MODES:
                mode = 'l'
            self.mode = mode
            self.w, self.h, self.ncolors = MODES[mode]
            self.fb = bytearray(self.w * self.h)
        self.pal = default_palette(self.ncolors)
        if mode == '2':
            self.pal = pad256([(0, 0, 0)] + [(170, 170, 170)] * 7 +
                              [(85, 85, 85)] + [(255, 255, 255)] * 7)
        self.view = (0, 0)      # PAN: where the display starts reading
        self._cells = {}

    def frame(self):
        """What the monitor shows: (pixel bytes, width, height)."""
        if self.text:
            return self.text_frame()
        fb, n = bytes(self.fb), self.w * self.h
        vx, vy = self.view
        start = vy * self.w + vx
        if not start:
            return fb, self.w, self.h
        # video memory is linear: panning shifts the whole picture and
        # wraps rows, as the EGA start address register does
        out = fb[start:start + n] if start > 0 else bytes(-start) + fb[:n + start]
        return out + bytes(n - len(out)), self.w, self.h

    def text_frame(self):
        cols, font = self.w // 2, charset()
        rows = []
        for r in range(self.h):
            line = self.fb[r * self.w:(r + 1) * self.w]
            cells = []
            for c in range(cols):
                key = (line[2 * c], line[2 * c + 1])
                cell = self._cells.get(key)
                if cell is None:
                    ch, at = key
                    fg, bg = at & 15, (at >> 4) & 7
                    glyph = font[ch * 8:ch * 8 + 8]
                    cell = [bytes(fg if b & (0x80 >> i) else bg for i in range(8))
                            for b in glyph]
                    self._cells[key] = cell
                cells.append(cell)
            for k in range(8):
                rows.append(b''.join(cell[k] for cell in cells))
        return b''.join(rows), cols * 8, self.h * 8


FRAME_MS = 15


class Stop(Exception):
    pass


class Player:
    def __init__(self, glpath):
        self.dir = os.path.dirname(os.path.abspath(glpath))
        self.files, self.order = load_gl(glpath)
        self.base = os.path.splitext(os.path.basename(glpath))[0].lower()
        self.screen = None
        self.pics, self.clips, self.pic_pals = {}, {}, {}
        self.font = None
        self.char_gap = self.space_gap = None
        self.keybuf = []
        self.when = {}
        self.vars = {}
        self.color = None
        self.color_set = False  # COLOR given since VIDEO (fills use 0 until then)
        self.bgcolor = 0
        self.fstyle = 0
        self.tran = False
        self.tran_cols = {0}
        self.offx = self.offy = 0
        self.window = None
        self.palette_set = False
        self.done = False
        self.dirty = True
        self.callstack, self.marks = [], []

    # ---------- helpers ----------
    def find(self, name, exts):
        name = name.strip().strip('"').strip().lower().replace('\\', '/')
        name = name.split('/')[-1]
        cands = []
        if '.' in name:
            cands.append(name)
            stem = name.rsplit('.', 1)[0]
        else:
            stem = name
        cands += [stem + e for e in exts]
        for c in cands:
            if c in self.files:
                return self.files[c]
        try:
            listing = {f.lower(): f for f in os.listdir(self.dir)}
        except OSError:
            listing = {}
        for c in cands:
            if c in listing:
                with open(os.path.join(self.dir, listing[c]), 'rb') as fh:
                    return fh.read()
        return None

    def num(self, args, i, default=0):
        if i >= len(args) or args[i] == '':
            return default
        a = args[i].strip().strip('"')
        try:
            return int(a, 0) if a.lower().startswith('0x') else int(a)
        except ValueError:
            pass
        try:
            return int(float(a))
        except ValueError:
            pass
        m = re.match(r'[-+]?\d+', a)
        if m:
            return int(m.group(0))
        v = self.vars.get(a.lstrip('@').lower())
        if v is not None:
            try:
                return int(v)
            except ValueError:
                return default
        return default

    def scr(self, hint=None):
        if self.screen is None:
            mode = 'l'
            if hint is not None:
                if hint.mode:
                    mode = hint.mode
                else:
                    for m, (w, h, _) in MODES.items():
                        if (w, h) == (hint.w, hint.h):
                            mode = m
                            break
            self.screen = Screen(mode)
            self.color = self.screen.ncolors - 1
        return self.screen

    def wait(self, cs, interruptible=True):
        """Wait cs hundredths of a second (None = forever). Returns key or None."""
        if interruptible and self.keybuf:
            return self.keybuf.pop(0)
        ms = None if cs is None else max(0, cs) * 10
        yield ('key' if interruptible else 'sleep', ms)
        if interruptible and self.keybuf:
            return self.keybuf.pop(0)
        return None

    def frame(self, ms=FRAME_MS):
        yield ('sleep', ms)

    def top(self, y, h):
        """GRASP origin is bottom-left; convert to a top-down row."""
        return self.screen.h - (y + self.offy) - h

    def apply_palette(self, pal):
        s = self.screen
        if pal:
            s.pal = pad256(pal)
            self.dirty = True

    def bounds(self, x, y, w, h, use_window=True):
        s = self.screen
        x0, y0, x1, y1 = 0, 0, s.w, s.h
        if use_window and self.window:
            x0, y0, x1, y1 = self.window
        dx0, dy0 = max(x, x0), max(y, y0)
        dx1, dy1 = min(x + w, x1), min(y + h, y1)
        if dx1 <= dx0 or dy1 <= dy0:
            return None
        return dx0, dy0, dx1, dy1

    def blit(self, img, x, y, tran=False, use_window=False):
        s = self.screen
        b = self.bounds(x, y, img.w, img.h, use_window)
        if not b:
            return
        dx0, dy0, dx1, dy1 = b
        fb, src, W = s.fb, img.pix, s.w
        cw = dx1 - dx0
        for yy in range(dy0, dy1):
            so = (yy - y) * img.w + (dx0 - x)
            do = yy * W + dx0
            if tran:
                tc = self.tran_cols
                row = src[so:so + cw]
                for i, v in enumerate(row):
                    if v not in tc:
                        fb[do + i] = v
            else:
                fb[do:do + cw] = src[so:so + cw]
        self.dirty = True

    def fade(self, n, img, x, y, speed, tran=False, use_window=True):
        s = self.screen
        b = self.bounds(x, y, img.w, img.h, use_window)
        if not b:
            return
        if n <= 0:
            self.blit(img, x, y, tran, use_window)
            yield from self.frame()
            return
        if n > 25:
            n = (n - 1) % 25 + 1
        dx0, dy0, dx1, dy1 = b
        rw, rh = dx1 - dx0, dy1 - dy0
        order = fade_order(n, rw, rh)
        duration = max(150, min(2000, 250 + speed // 2))
        steps = max(1, duration // 25)
        per = (len(order) + steps - 1) // steps
        fb, src, W, IW = s.fb, img.pix, s.w, img.w
        sx0, sy0 = dx0 - x, dy0 - y
        tc = self.tran_cols if tran else ()
        for st in range(steps):
            for idx in order[st * per:(st + 1) * per]:
                ry, rx = divmod(idx, rw)
                v = src[(sy0 + ry) * IW + sx0 + rx]
                if v not in tc:
                    fb[(dy0 + ry) * W + dx0 + rx] = v
            self.dirty = True
            yield ('sleep', duration // steps)

    def plot(self, x, y):
        s = self.screen
        x += self.offx
        y = s.h - 1 - (y + self.offy)
        if 0 <= x < s.w and 0 <= y < s.h:
            s.fb[y * s.w + x] = self.color & 255
            self.dirty = True

    def line(self, x0, y0, x1, y1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.plot(x0, y0)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def draw_glyph(self, ch, x, y, color):
        f, s = self.font, self.screen
        g = f.glyph(ch)
        lo, hi = f.extent(ch)
        if g is None or hi <= lo:
            return
        ty = self.top(y, f.h)
        for r in range(f.h):
            yy = ty + r
            if not 0 <= yy < s.h:
                continue
            rowbits = g[r * f.bpr:(r + 1) * f.bpr]
            for c in range(lo, hi):
                if rowbits[c >> 3] & (0x80 >> (c & 7)):
                    xx = x + self.offx + c - lo
                    if 0 <= xx < s.w:
                        s.fb[yy * s.w + xx] = color & 255
        self.dirty = True

    # FSTYLE 0-6, from the GRASP 1.10 interpreter: copies drawn per character
    # as (dx, dy, use background colour), then the extra advance.
    FSTYLES = {0: ([(0, 0, 0)], 0),
               1: ([(0, 0, 0), (1, 0, 0)], 1),          # bold across
               2: ([(0, 0, 0), (0, 1, 0)], 0),          # bold down
               3: ([(0, 0, 1), (1, 1, 0)], 1),          # shadows in the
               4: ([(0, 0, 1), (-1, 1, 0)], 1),         # COLOR background
               5: ([(0, 0, 1), (2, 2, 0)], 2),
               6: ([(0, 0, 1), (-2, 2, 0)], 1)}

    def draw_text(self, x, y, text):
        f = self.font
        if not f:
            return x
        copies, extra = self.FSTYLES.get(self.fstyle, self.FSTYLES[0])
        gap = f.gap if self.char_gap is None else self.char_gap
        space = f.space if self.space_gap is None else self.space_gap
        for ch in text.encode('latin-1', 'replace'):
            if ch == 32:
                x += space
                continue
            for dx, dy, bg in copies:
                self.draw_glyph(ch, x + dx, y + dy,
                                self.bgcolor if bg else self.color)
            lo, hi = f.extent(ch)
            x += extra + hi - lo + gap
        return x

    def put_text(self, col, y, text):
        """TEXT in a text mode: character cells, row 0 at the bottom."""
        s = self.screen
        row = s.h - 1 - (y + self.offy)
        col += self.offx
        attr = ((self.bgcolor & 7) << 4) | (self.color & 15)
        if not 0 <= row < s.h:
            return
        for ch in text.encode('latin-1', 'replace'):
            if 0 <= col < s.w // 2:
                o = row * s.w + 2 * col
                s.fb[o:o + 2] = bytes((ch, attr))
            col += 1
        self.dirty = True

    # ---------- main loop ----------
    def pick_script(self):
        txts = [n for n in self.order if n.endswith('.txt')]
        for n in txts:
            if n.rsplit('.', 1)[0] == self.base:
                return n
        if not txts:
            raise ValueError('no GRASP script (.TXT) inside this GL file')
        return txts[0]

    def load_script(self, name):
        data = self.find(name, ['.txt'])
        if data is None:
            raise Stop()
        self.prog, self.labels = parse_script(data.decode('latin-1'))
        self.pc = 0

    def goto(self, label):
        label = label.strip().strip('"').lower()
        if label in self.labels:
            self.pc = self.labels[label]

    def run(self):
        self.load_script(self.pick_script())
        slice_start = time.monotonic()
        while not self.done:
            if self.pc >= len(self.prog):
                if self.callstack:
                    self.prog, self.labels, self.pc = self.callstack.pop()
                    continue
                break
            if self.keybuf and self.keybuf[0] in self.when:
                self.goto(self.when[self.keybuf.pop(0)])
                continue
            cmd, args = self.prog[self.pc]
            self.pc += 1
            h = getattr(self, 'c_' + cmd, None)
            if h is None:
                continue
            try:
                r = h(args)
                if hasattr(r, 'send'):
                    yield from r
                    slice_start = time.monotonic()
            except Stop:
                break
            except Exception as e:  # keep playing past broken commands
                print('GL Player: %s %s: %s' % (cmd, ','.join(args), e),
                      file=sys.stderr)
            # Don't let a run of commands that never wait freeze the window.
            if time.monotonic() - slice_start > 0.03:
                yield ('sleep', 1)
                slice_start = time.monotonic()

    # ---------- commands ----------
    def c_video(self, a):
        mode = (a[0].strip().lower()[:1] if a else 'l') or 'l'
        if self.screen is None:
            self.screen = Screen(mode)
        else:
            self.screen.set_mode(mode)
        self.color = self.screen.ncolors - 1
        self.color_set = False
        self.palette_set = False
        self.dirty = True

    def c_mode(self, a):
        """GRASP 1.x CGA colours: MODE background,palette (palettes 0-5;
        in 640x200 two-colour mode the first value is the foreground)."""
        s = self.scr()
        if s.mode not in ('a', 'c'):
            return
        pal = list(s.pal)
        c = self.num(a, 0) & 15
        if s.ncolors == 2:
            pal[1] = EGA16[c or 7]
        else:
            pal[0] = EGA16[c]
            n = self.num(a, 1) if len(a) > 1 else None
            if n is not None and 0 <= n < len(GRASP_CGA):
                pal[1:4] = [EGA16[i] for i in GRASP_CGA[n]]
        self.apply_palette(pal)
        self.palette_set = True

    def c_pload(self, a):
        d = self.find(a[0], ['.pic', '.gif'])
        if d is None:
            return
        hint = self.screen.mode if self.screen else None
        n = self.num(a, 1, 1)
        self.pics[n] = decode_pic(d, hint)
        self.pic_pals[n] = self.pics[n].pal    # PALETTE n still works after PFREE

    def c_cload(self, a):
        d = self.find(a[0], ['.clp', '.pic', '.gif'])
        if d is None:
            return
        hint = self.screen.mode if self.screen else None
        try:
            img = decode_clp(d, hint)
        except Exception:
            img = decode_pic(d, hint)
        self.clips[self.num(a, 1, 1)] = img

    def _free(self, store, a):
        if not a:
            store.clear()
            return
        nums = [self.num(a, i) for i in range(len(a)) if a[i] != '-']
        if '-' in a and len(nums) >= 2:
            for n in range(nums[0], nums[-1] + 1):
                store.pop(n, None)
        for n in nums:
            store.pop(n, None)

    def c_pfree(self, a):
        self._free(self.pics, a)

    def c_cfree(self, a):
        self._free(self.clips, a)

    def c_palette(self, a):
        n = self.num(a, 0, 1)
        pic = self.pics.get(n)
        pal = pic.pal if pic else self.pic_pals.get(n)
        self.scr(pic)
        if pal:
            self.apply_palette(pal)
            self.palette_set = True

    def c_pfade(self, a):
        fade, buf = self.num(a, 0), self.num(a, 1, 1)
        speed, delay = self.num(a, 2), self.num(a, 3)
        if buf == 0:
            # buffer 0: fade the window to the current colour
            s = self.scr()
            x0, y0, x1, y1 = self.window or (0, 0, s.w, s.h)
            fill = 32 if s.text else self.fill_color()
            pic = Img(x1 - x0, y1 - y0, bytes([fill]) * ((x1 - x0) * (y1 - y0)))
            yield from self.fade(fade, pic, x0, y0, speed)
        else:
            pic = self.pics.get(buf)
            if not pic:
                return
            s = self.scr(pic)
            if not self.palette_set and pic.pal:
                self.apply_palette(pic.pal)
            x, yo = pic.xoff, pic.yoff
            if x + pic.w > s.w or yo + pic.h > s.h:
                # PC Paint stores offsets that are not screen positions on
                # full-screen pictures; GRASP draws those at the origin
                x = yo = 0
            yield from self.fade(fade, pic, x, s.h - yo - pic.h, speed)
        if delay:
            yield from self.wait(delay)

    # GRASP 1.x ("OLDGRASP") called PFADE plain FADE: FADE effect,buffer,speed,delay
    c_fade = c_pfade

    def c_cfade(self, a):
        fade, x, y = self.num(a, 0), self.num(a, 1), self.num(a, 2)
        clip = self.clips.get(self.num(a, 3, 1))
        speed, delay = self.num(a, 4), self.num(a, 5)
        if not clip:
            return
        self.scr(clip)
        yield from self.fade(fade, clip, x + self.offx, self.top(y, clip.h),
                             speed, tran=self.tran, use_window=False)
        if delay:
            yield from self.wait(delay)

    def c_putup(self, a):
        x, y = self.num(a, 0), self.num(a, 1)
        clip = self.clips.get(self.num(a, 2, 1))
        if not clip:
            return
        self.scr(clip)
        self.blit(clip, x + self.offx, self.top(y, clip.h), self.tran)
        yield from self.frame(1)
        delay = self.num(a, 3)
        if delay:
            yield from self.wait(delay)

    def _move(self, a, erase):
        """FLY/FLOAT x1,y1,x2,y2,incr,delay,clips...: one clip per frame,
        stepping incr pixels along the line, as GRASP 1.10 does. A move
        ends on reaching x2,y2; when start = end each clip is shown once."""
        x1, y1, x2, y2 = (self.num(a, i) for i in range(4))
        incr, delay = max(1, abs(self.num(a, 4, 1))), self.num(a, 5)
        ids, rest = [], a[6:]
        for i, t in enumerate(rest):
            if t.strip() == '-' and ids and i + 1 < len(rest):
                ids += range(ids[-1] + 1, self.num(rest, i + 1))   # 1,-,12
            else:
                ids.append(self.num(rest, i))
        clips = [c for c in (self.clips.get(n) for n in ids) if c]
        if not clips and self.clips:
            clips = [self.clips[min(self.clips)]]
        if not clips:
            return
        s = self.scr(clips[0])
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        sx, sy = (1 if x2 >= x1 else -1), (1 if y2 >= y1 else -1)
        still = dx == 0 and dy == 0
        err = max(dx, dy) // 2
        x, y, i, left = x1, y1, 0, len(clips)

        def done():
            return x == x2 and y == y2 and (left <= 0 or not still)

        while not done():
            c = clips[i % len(clips)]
            px, py = x + self.offx, self.top(y, c.h)
            saved = None
            if erase:
                b = self.bounds(px, py, c.w, c.h, False)
                if b:
                    saved = (b, [bytes(s.fb[r * s.w + b[0]:r * s.w + b[2]])
                                 for r in range(b[1], b[3])])
            self.blit(c, px, py, self.tran)
            yield ('sleep', max(FRAME_MS, delay * 10))
            for _ in range(incr):          # Bresenham, like the original
                if x == x2 and y == y2:
                    break
                if dx > dy:
                    x += sx
                    err -= dy
                    if err < 0:
                        err += dx
                        y += sy
                else:
                    y += sy
                    err -= dx
                    if err < 0:
                        err += dy
                        x += sx
            i += 1
            left -= 1
            if saved and not done():
                (bx0, by0, bx1, _), rows = saved
                for r, row in enumerate(rows):
                    o = (by0 + r) * s.w + bx0
                    s.fb[o:o + len(row)] = row
                self.dirty = True

    def c_fly(self, a):
        return self._move(a, False)

    def c_float(self, a):
        return self._move(a, True)

    def c_waitkey(self, a):
        t = self.num(a, 0, 0) if a and a[0] else 0
        key = yield from self.wait(t if t > 0 else None)
        if len(a) > 1 and key is None:
            # WAITKEY time,label: go to the label if no key came in time
            self.goto(a[1])

    c_wait = c_waitkey      # GRASP 1.x: WAIT and WAITKEY share a handler

    def c_pan(self, a):
        """PAN x1,y1,x2,y2: move the display start one pixel per frame."""
        s = self.scr()
        if s.text:
            return
        x1, y1, x2, y2 = (self.num(a, i) for i in range(4))
        steps = max(abs(x2 - x1), abs(y2 - y1))
        for i in range(steps + 1):
            if steps:
                s.view = (x1 + (x2 - x1) * i // steps,
                          y1 + (y2 - y1) * i // steps)
            else:
                s.view = (x2, y2)
            self.dirty = True
            yield ('sleep', 16)

    def c_ifkey(self, a):
        if len(a) >= 2 and self.keybuf:
            want = a[0].strip().strip('"').lower()
            if self.keybuf[0] == want:
                self.keybuf.pop(0)
                self.goto(a[1])

    def c_when(self, a):
        if len(a) >= 2:
            self.when[a[0].strip().strip('"').lower()] = a[1]
        elif a:
            self.when.pop(a[0].strip().strip('"').lower(), None)

    def c_goto(self, a):
        if a:
            self.goto(a[0])

    def c_gosub(self, a):
        if a:
            self.callstack.append((self.prog, self.labels, self.pc))
            self.goto(a[0])

    def c_return(self, a):
        if self.callstack:
            self.prog, self.labels, self.pc = self.callstack.pop()
        else:
            self.done = True

    def c_mark(self, a):
        self.marks.append([self.pc, self.num(a, 0, 1)])

    def c_loop(self, a):
        if not self.marks:
            return
        m = self.marks[-1]
        m[1] -= 1
        if m[1] > 0:
            self.pc = m[0]
        else:
            self.marks.pop()

    def c_exit(self, a):
        self.done = True

    def c_link(self, a):
        if not a:
            return
        name = a[0].strip().strip('"')
        if self.find(name, ['.txt']) is None:
            gl = self.find(name, ['.gl'])
            if gl is None:
                raise Stop()
            # chain to another GL file in the same directory
            for f in os.listdir(self.dir):
                if f.lower() in (name.lower(), name.lower() + '.gl'):
                    other = Player(os.path.join(self.dir, f))
                    self.files, self.order = other.files, other.order
                    self.base = other.base
                    name = other.pick_script()
                    break
        self.load_script(name)
        self.callstack, self.marks = [], []
        if len(a) > 1:
            self.goto(a[1])

    def c_call(self, a):
        if not a:
            return
        saved = (self.prog, self.labels, self.pc)
        self.load_script(a[0])
        self.callstack.append(saved)
        if len(a) > 1:
            self.goto(a[1])

    def c_clearscr(self, a):
        """Fill the window with the current colour (GRASP 1.x behaviour)."""
        s = self.scr()
        if s.text:
            s.fb[0::2] = b' ' * (len(s.fb) // 2)
            s.fb[1::2] = bytes([self.fill_color() or 7]) * (len(s.fb) // 2)
        else:
            x0, y0, x1, y1 = self.window or (0, 0, s.w, s.h)
            span = bytes([self.fill_color()]) * (x1 - x0)
            for r in range(y0, y1):
                s.fb[r * s.w + x0:r * s.w + x1] = span
        self.dirty = True
        yield from self.frame(1)

    c_cls = c_clearscr

    def c_resetscr(self, a):
        s = self.scr()
        s.set_mode(s.mode)
        self.window = None
        self.palette_set = False
        self.dirty = True
        yield from self.frame(1)

    def fill_color(self):
        """Colour for CLEARSCR and buffer-0 fades: GRASP 1.x resets the
        colour to 0 on VIDEO, so before any COLOR command fills are black."""
        return (self.color if self.color_set else 0) & 255

    def c_color(self, a):
        self.scr()
        self.color = self.num(a, 0, 15)
        self.color_set = True
        if len(a) > 1:
            self.bgcolor = self.num(a, 1)

    def c_fstyle(self, a):
        self.fstyle = self.num(a, 0)

    def c_point(self, a):
        self.scr()
        self.plot(self.num(a, 0), self.num(a, 1))
        if len(a) >= 4:
            self.line(self.num(a, 0), self.num(a, 1),
                      self.num(a, 2), self.num(a, 3))

    def c_line(self, a):
        self.scr()
        self.line(*(self.num(a, i) for i in range(4)))

    def fill_rect(self, x0, y0, x1, y1):
        """Fill an inclusive rectangle given in GRASP (bottom-left) coords."""
        s = self.screen
        x0, x1 = max(0, x0 + self.offx), min(s.w - 1, x1 + self.offx)
        r0 = max(0, s.h - 1 - (y1 + self.offy))
        r1 = min(s.h - 1, s.h - 1 - (y0 + self.offy))
        if x1 < x0 or r1 < r0:
            return
        span = bytes([self.color & 255]) * (x1 - x0 + 1)
        for r in range(r0, r1 + 1):
            s.fb[r * s.w + x0:r * s.w + x1 + 1] = span
        self.dirty = True

    def c_box(self, a):
        self.scr()
        x0, y0, x1, y1 = (self.num(a, i) for i in range(4))
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        t = max(1, self.num(a, 4, 1))
        if 2 * t > min(x1 - x0, y1 - y0):
            # thick enough to cover the inside (old GRASP scripts fill
            # the screen with BOX 0,0,319,199,100)
            self.fill_rect(x0, y0, x1, y1)
        else:
            t -= 1
            self.fill_rect(x0, y0, x1, y0 + t)
            self.fill_rect(x0, y1 - t, x1, y1)
            self.fill_rect(x0, y0, x0 + t, y1)
            self.fill_rect(x1 - t, y0, x1, y1)
        yield from self.frame(1)

    def c_circle(self, a):
        self.scr()
        cx, cy, xr = self.num(a, 0), self.num(a, 1), self.num(a, 2)
        yr = self.num(a, 3, xr)
        n = max(16, int((xr + yr) * 3))
        pts = [(cx + round(xr * math.cos(2 * math.pi * i / n)),
                cy + round(yr * math.sin(2 * math.pi * i / n)))
               for i in range(n + 1)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            self.line(xa, ya, xb, yb)

    def c_fload(self, a):
        d = self.find(a[0], ['.fnt', '.set']) if a else None
        if d:
            self.font = Font(d)
            self.char_gap = self.space_gap = None    # back to the font's own

    def c_ffree(self, a):
        self.font = None

    def c_fgaps(self, a):
        self.char_gap = self.num(a, 0, 1)
        if len(a) > 1:
            self.space_gap = self.num(a, 1)

    def c_text(self, a):
        self.scr()
        if len(a) < 3:
            return
        text = ','.join(a[2:]) if not a[2].startswith('"') else a[2]
        delay = 0
        if a[2].startswith('"') and len(a) > 3:
            delay = self.num(a, 3)
        text = text.strip().strip('"')
        x, y = self.num(a, 0), self.num(a, 1)
        if self.screen.text:
            self.put_text(x, y, text)
            yield from self.frame(1)
            return
        if delay:
            for ch in text:
                x = self.draw_text(x, y, ch)
                yield from self.wait(delay, False)
        else:
            self.draw_text(x, y, text)
            yield from self.frame(1)

    def c_offset(self, a):
        self.offx, self.offy = self.num(a, 0), self.num(a, 1)

    def c_window(self, a):
        s = self.scr()
        if len(a) < 4:
            self.window = None
            return
        x0, y0, x1, y1 = (self.num(a, i) for i in range(4))
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        self.window = (max(0, x0), max(0, s.h - 1 - y1),
                       min(s.w, x1 + 1), min(s.h, s.h - y0))

    def c_tran(self, a):
        self.tran = bool(a) and a[0].strip().lower() in ('on', '1', 'yes')
        cols = {self.num(a, i) for i in range(1, len(a))}
        self.tran_cols = cols or {0}

    def c_chgcolor(self, a):
        s = self.scr()
        pal = list(s.pal)
        for i in range(0, len(a) - 1, 2):
            idx = self.num(a, i) & 255
            pal[idx] = ega64(self.num(a, i + 1) & 63)
        self.apply_palette(pal)
        self.palette_set = True

    def c_setcolor(self, a):
        s = self.scr()
        pal = list(s.pal)
        for i in range(min(16, len(a))):
            pal[i] = ega64(self.num(a, i) & 63)
        self.apply_palette(pal)
        self.palette_set = True

    def c_setrgb(self, a):
        s = self.scr()
        pal = list(s.pal)
        idx = self.num(a, 0) & 255
        pal[idx] = tuple(min(255, self.num(a, i) * 255 // 63) for i in (1, 2, 3))
        self.apply_palette(pal)
        self.palette_set = True

    def c_set(self, a):
        if len(a) >= 2:
            self.vars[a[0].strip().lstrip('@').lower()] = a[1].strip()

    def c_noise(self, a):
        d = self.num(a, 2)
        if d:
            yield from self.wait(d, False)


# --------------------------------------------------------------------------
# Tk front end: DOS-style file menu + player window
# --------------------------------------------------------------------------
BLUE, CYAN, WHITE, YELLOW, BLACK = '#0000aa', '#00aaaa', '#ffffff', '#ffff55', '#000000'

# Display emulation: name -> (target palette or None, dither strength, mono?)
DISPLAYS = ['VGA', 'EGA', 'CGA', 'MONO']
DISPLAY_PALS = {
    'EGA': (EGA16, 40),
    'CGA': ([(0, 0, 0), (85, 255, 255), (255, 85, 255), (255, 255, 255)], 90),
    'MONO': ([(0, 0, 0), (0, 85, 20), (40, 170, 60), (110, 255, 130)], 70),
}
BAYER2 = [[0, 2], [3, 1]]          # 2x2 ordered dither matrix


def display_tables(pal, display):
    """Per dither position (py, px): (R, G, B) translate tables idx -> value."""
    target, strength = DISPLAY_PALS[display]
    mono = display == 'MONO'
    out = {}
    for py in range(2):
        for px in range(2):
            off = (BAYER2[py][px] + 0.5) / 4.0 - 0.5
            rt, gt, bt = bytearray(256), bytearray(256), bytearray(256)
            for i, (r, g, b) in enumerate(pal):
                if mono:
                    lum = 0.299 * r + 0.587 * g + 0.114 * b + off * strength
                    lvl = max(0, min(3, int(round(lum / 85.0))))
                    c = target[lvl]
                else:
                    r2, g2, b2 = (v + off * strength for v in (r, g, b))
                    c = min(target, key=lambda t: (t[0] - r2) ** 2 * 3 +
                            (t[1] - g2) ** 2 * 4 + (t[2] - b2) ** 2 * 2)
                rt[i], gt[i], bt[i] = c
            out[(py, px)] = (bytes(rt), bytes(gt), bytes(bt))
    return out


def short_path(path):
    """Show the home folder as ~ (shorter, and keeps the user name off screen)."""
    home = os.path.expanduser('~')
    if path == home or path.startswith(home + os.sep):
        return '~' + path[len(home):]
    return path


class App:
    def __init__(self, root, directory):
        self.root, self.dir = root, directory
        root.title('GL Player')
        root.configure(bg=BLACK)
        root.geometry('960x640')
        root.minsize(320, 240)
        self.canvas = tk.Canvas(root, bg=BLUE, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        fams = set(tkfont.families())
        fam = next((f for f in ('JetBrainsMono Nerd Font', 'JetBrains Mono',
                                'DejaVu Sans Mono', 'Noto Sans Mono',
                                'Adwaita Mono') if f in fams), 'TkFixedFont')
        self.font = tkfont.Font(family=fam, size=13)
        self.bold = tkfont.Font(family=fam, size=13, weight='bold')
        self.files = sorted((f for f in os.listdir(directory)
                             if f.lower().endswith('.gl')
                             and os.path.isfile(os.path.join(directory, f))),
                            key=str.lower)
        self.sel, self.scroll = 0, 0
        self.status = ''
        self.mode = 'menu'
        self.player = self.gen = None
        self.after_id = None
        self.waiting_key = False
        self.photo = None
        self.display = 0
        self.tab_cache = {}
        self.osd_id = None
        root.bind('<Key>', self.on_key)
        self.canvas.bind('<Configure>', lambda e: self.redraw())
        root.protocol('WM_DELETE_WINDOW', root.destroy)
        root.after(50, root.focus_force)

    # ---------- menu ----------
    def redraw(self):
        if self.mode == 'menu':
            self.draw_menu()
        else:
            self.render(force=True)

    def draw_menu(self):
        c = self.canvas
        c.delete('all')
        c.configure(bg=BLUE)
        W, H = max(c.winfo_width(), 100), max(c.winfo_height(), 100)
        lh = self.font.metrics('linespace') + 4
        c.create_rectangle(0, 0, W, lh + 6, fill=CYAN, outline='')
        c.create_text(W // 2, lh // 2 + 3, text='GL PLAYER  -  GRASP Animation Viewer',
                      fill=BLACK, font=self.bold)
        c.create_text(12, lh + 18, anchor='nw', fill=YELLOW, font=self.font,
                      text='Directory: ' + short_path(self.dir))
        top = lh * 2 + 24
        bottom = H - lh * 2 - 10
        rows = max(1, (bottom - top) // lh)
        if not self.files:
            c.create_text(W // 2, (top + bottom) // 2, fill=WHITE, font=self.font,
                          text='No .GL files found in this directory.')
        else:
            if self.sel < self.scroll:
                self.scroll = self.sel
            elif self.sel >= self.scroll + rows:
                self.scroll = self.sel - rows + 1
            boxw = min(W - 40, max(420, max(self.font.measure(f) for f in self.files) + 160))
            x0 = (W - boxw) // 2
            c.create_rectangle(x0 - 4, top - 6, x0 + boxw + 4, top + rows * lh + 6,
                               outline=WHITE, width=2)
            for i, f in enumerate(self.files[self.scroll:self.scroll + rows]):
                idx = self.scroll + i
                y = top + i * lh
                fg = WHITE
                if idx == self.sel:
                    c.create_rectangle(x0, y, x0 + boxw, y + lh, fill=CYAN, outline='')
                    fg = BLACK
                try:
                    size = os.path.getsize(os.path.join(self.dir, f))
                except OSError:
                    size = 0
                c.create_text(x0 + 12, y + 2, anchor='nw', text=f, fill=fg,
                              font=self.font)
                c.create_text(x0 + boxw - 12, y + 2, anchor='ne', fill=fg,
                              font=self.font, text='{:,} bytes'.format(size))
            if len(self.files) > rows:
                c.create_text(x0 + boxw, top + rows * lh + 10, anchor='ne',
                              fill=YELLOW, font=self.font,
                              text='%d of %d' % (self.sel + 1, len(self.files)))
        if self.status:
            c.create_text(W // 2, H - lh * 2, fill=YELLOW, font=self.font,
                          text=self.status)
        c.create_rectangle(0, H - lh - 6, W, H, fill=CYAN, outline='')
        c.create_text(W // 2, H - lh // 2 - 3, fill=BLACK, font=self.font,
                      text='↑↓ Select   ENTER Play   ESC Quit   '
                           'TAB/F1-F4 Display: %s   (playing: ESC = back)'
                           % DISPLAYS[self.display])

    def set_display(self, i):
        self.display = i % len(DISPLAYS)
        if self.mode == 'menu':
            self.draw_menu()
            return
        self.render(force=True)
        c = self.canvas
        c.delete('osd')
        W = max(1, c.winfo_width())
        c.create_rectangle(W - 150, 8, W - 8, 40, fill=BLUE, outline=WHITE,
                           tags='osd')
        c.create_text(W - 79, 24, text='Display: ' + DISPLAYS[self.display],
                      fill=WHITE, font=self.font, tags='osd')
        if self.osd_id:
            self.root.after_cancel(self.osd_id)
        self.osd_id = self.root.after(1500, lambda: c.delete('osd'))

    def on_key(self, e):
        ks = e.keysym
        if ks in ('Tab', 'ISO_Left_Tab'):
            self.set_display(self.display + (-1 if ks == 'ISO_Left_Tab' else 1))
            return 'break'
        if ks in ('F1', 'F2', 'F3', 'F4'):
            self.set_display(int(ks[1]) - 1)
            return 'break'
        if self.mode == 'menu':
            n = len(self.files)
            if ks == 'Escape':
                self.root.destroy()
            elif ks == 'Up' and n:
                self.sel = (self.sel - 1) % n
            elif ks == 'Down' and n:
                self.sel = (self.sel + 1) % n
            elif ks == 'Prior' and n:
                self.sel = max(0, self.sel - 10)
            elif ks == 'Next' and n:
                self.sel = min(n - 1, self.sel + 10)
            elif ks == 'Home':
                self.sel = 0
            elif ks == 'End' and n:
                self.sel = n - 1
            elif ks in ('Return', 'KP_Enter') and n:
                self.start(self.files[self.sel])
                return
            else:
                return
            self.draw_menu()
            return
        # playing
        if ks == 'Escape':
            self.stop('')
            return
        if ks in ('Shift_L', 'Shift_R', 'Control_L', 'Control_R', 'Alt_L',
                  'Alt_R', 'Super_L', 'Super_R', 'Caps_Lock'):
            return
        name = {'Return': 'enter', 'KP_Enter': 'enter', 'space': ' '}.get(ks)
        if name is None:
            name = e.char.lower() if e.char and e.char.isprintable() else ks.lower()
        p = self.player
        if len(p.keybuf) < 16:
            p.keybuf.append(name)
        if self.waiting_key:
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.step()

    # ---------- playback ----------
    def start(self, fname):
        try:
            self.player = Player(os.path.join(self.dir, fname))
            self.player.pick_script()
        except Exception as ex:
            self.status = '%s: %s' % (fname, ex)
            self.draw_menu()
            return
        self.status = ''
        self.mode = 'play'
        self.canvas.delete('all')
        self.canvas.configure(bg=BLACK)
        self.img_item = self.canvas.create_image(0, 0, anchor='center')
        self.last_size = None
        self.gen = self.player.run()
        self.step()

    def stop(self, msg):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        if self.gen:
            self.gen.close()
        self.gen = self.player = None
        self.photo = None
        self.mode = 'menu'
        self.status = msg
        self.draw_menu()

    def step(self):
        self.after_id = None
        self.waiting_key = False
        try:
            kind, ms = next(self.gen)
        except StopIteration:
            self.stop('')
            return
        except Exception as ex:
            self.stop('Playback error: %s' % ex)
            return
        self.render()
        self.waiting_key = kind == 'key'
        if ms is not None:
            self.after_id = self.root.after(max(1, int(ms)), self.step)

    def render(self, force=False):
        p = self.player
        if not p or not p.screen or not (p.dirty or force):
            return
        p.dirty = False
        s = p.screen
        fb, sw, sh = s.frame()
        rgb = bytearray(len(fb) * 3)
        disp = DISPLAYS[self.display]
        if disp == 'VGA':
            rgb[0::3] = fb.translate(bytes(c[0] for c in s.pal))
            rgb[1::3] = fb.translate(bytes(c[1] for c in s.pal))
            rgb[2::3] = fb.translate(bytes(c[2] for c in s.pal))
        else:
            key = (disp, tuple(s.pal))
            if self.tab_cache.get('key') != key:
                self.tab_cache = {'key': key, 'tabs': display_tables(s.pal, disp)}
            tabs = self.tab_cache['tabs']
            w = sw
            for y in range(sh):
                row = fb[y * w:(y + 1) * w]
                base = y * w * 3
                for px in range(2):
                    sub = row[px::2]
                    t = tabs[(y & 1, px)]
                    for ch in range(3):
                        rgb[base + px * 3 + ch:base + w * 3:6] = sub.translate(t[ch])
        img = tk.PhotoImage(data=b'P6 %d %d 255\n' % (sw, sh) + bytes(rgb),
                            format='PPM')
        c = self.canvas
        W, H = max(1, c.winfo_width()), max(1, c.winfo_height())
        k = max(1, min(W // sw, H // sh))
        if k > 1:
            img = img.zoom(k)
        self.photo = img
        c.itemconfigure(self.img_item, image=img)
        c.coords(self.img_item, W // 2, H // 2)


def main():
    directory = os.getcwd()
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        directory = os.path.abspath(sys.argv[1])
    root = tk.Tk(className='gl-player')
    App(root, directory)
    root.mainloop()


if __name__ == '__main__':
    main()
