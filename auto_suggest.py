#!/usr/bin/env python3
"""Automatic suggestions for WSI Thumbnail Review (Pillow only, no GUI).

Looks at the cached thumbnails of one folder and, block by block (accession + block field), proposes

  move   slides that probably should go to the exclude folder: empty files (0 bytes), duplicate H&E
         sections, duplicate stains, an H&E that does not look like the stained sections
  check  slides the program could not judge (no tissue found, tissue shape unlike the H&E, or a turn
         that another pose explains almost as well: reason orientation_unsure, best guess in the note)
  reg    stained slides that sit rotated / mirrored relative to the reference H&E, with the angle and
         how sure the call is (several stains agree / the stain lies like a turned H&E copy / one slide)
  ref    the H&E the others were compared with

Everything here is a SUGGESTION from tissue outlines on small thumbnails: nothing is moved or
written by this module, and the reviewer decides. Typical error sources are round or very small
tissue (the angle is ambiguous), control tissue on the same glass, and pen marks.

    python auto_suggest.py <folder> [--out suggestions.csv] [--limit n] [--workers n] [--cache dir]
"""
import csv
import hashlib
import json
import math
import multiprocessing
import operator
import os
import re
import sys
import time
import types
import zlib
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait

from PIL import Image, ImageChops, ImageFilter, ImageOps

__all__ = ["analyse", "Suggestion", "thumb_path_for", "CSV_NAME", "FIELDS"]

CSV_NAME = "auto_suggest.csv"
FIELDS = ["file", "action", "reason", "ref", "score", "angle", "flip", "note"]
EXTS = (".svs", ".tif", ".tiff")
CACHE_DIR = ".wsi_thumbs"

WORK = 256      # analysis size (long side, px)
GRID = 48       # grid for connected components
N = 64          # size of the normalised tissue signature

MATCH_OK = 0.60       # at or above: same tissue as the reference
MATCH_LOW = 0.45      # below: does not look like the reference
IDENTITY_SLACK = 0.06  # a rotation must beat "as scanned" by this much to be reported
FLIP_SLACK = 0.05      # a mirrored fit must beat the best unmirrored fit by this much
SET_MARGIN = 0.08      # a stain belongs to another H&E only if it fits that one this much better
TURN_COST = 0.10       # choosing the reference H&E: a fit that needs a turn is worth this much less
INK_PIXELS = 8         # pen-coloured pixels (see _ink_fraction) from which an H&E counts as marked
MIN_TURN = 25          # smaller turns are within the error of the estimate and not reported
PARTIAL_STAINS = ("sish", "fish")   # scanned as a small region: the shape cannot be compared with the H&E

# Orientation uses its own score ("pose fit"): outline + density + the outline of the DENSE tissue
# (fat and pale gaps look alike in H&E and immunostains, so the dense outline carries the inner
# structure that a round or symmetric outline lacks). Same-tissue decisions (duplicate, unlike) keep
# the plain 0.5 outline + 0.5 density fit above, so their thresholds keep their meaning.
W_OUTLINE, W_DENSITY, W_DENSE = 0.25, 0.25, 0.50
POSE_MIN = 0.50        # pose fit needed before a turn is reported at all
SOLO_GAIN_P = 0.10     # one stain alone: its turned pose must beat "as scanned" by this (pose fit) ...
UNIQUE_P = 0.03        # ... and beat every clearly different pose by this; otherwise "check"
VOTE_GAIN_P = 0.04     # a stain asks for a batch turn when that turn beats "as scanned" by this
LIKE_MARGIN = 0.07     # a stain lies like H&E g (not like the reference) when its as-scanned fit to g is
                       # this much better, while g and the reference are turned copies (wrong-way margins
                       # on the benchmark stay below 0.06)
TWIN_MARGIN = 0.01     # turned H&E copies: the summed as-scanned fit of the stains must differ by this
                       # much per stain before it decides the reference
DISTINCT = 40          # poses this far apart (or mirrored) count as different answers
FLIP_SLACK_P = 0.04    # a mirrored pose must beat the best unmirrored one by this (pose fit) to be used
CLEAR_POSE = 0.015     # two H&E count as turned copies only when the turn is clear: its pose fit beats every
CLEAR_GAIN = 0.15      # clearly different pose by CLEAR_POSE, or its fit beats "as scanned" by CLEAR_GAIN.
                       # A relation that is neither (e.g. a 160 deg turn and a mirror fit alike, often because
                       # uneven glass spoilt one outline) does not overrule "scanned alike".



class Suggestion(dict):
    """One row: file, action (move/check/reg/ref), reason code, ref file, score, angle, flip, note."""
    __getattr__ = dict.get


# ----------------------------------------------------------------------------
# tissue signature
# ----------------------------------------------------------------------------
def _mode(hist, lo, hi):
    return max(range(lo, hi), key=lambda v: hist[v])


def _tissue_score(path):
    """(rgb, score): score = how far each pixel is from the glass background (grey level or colour)."""
    im = Image.open(path)
    im.draft("RGB", (WORK * 2, WORK * 2))
    im = im.convert("RGB")
    im.thumbnail((WORK, WORK), Image.BILINEAR)
    g = im.convert("L").filter(ImageFilter.GaussianBlur(1))
    dark = ImageChops.subtract(Image.new("L", g.size, _mode(g.histogram(), 128, 256)), g)
    sat = im.convert("HSV").getchannel("S").filter(ImageFilter.GaussianBlur(1))
    sat = ImageChops.subtract(sat, Image.new("L", g.size, _mode(sat.histogram(), 0, 128)))
    return im, ImageChops.lighter(dark, sat)


def _components(mask, w, h):
    """4-connected components of a bytes mask, largest first (lists of pixel indices)."""
    seen = bytearray(w * h)
    out = []
    for i in range(w * h):
        if mask[i] and not seen[i]:
            stack, pix = [i], []
            seen[i] = 1
            while stack:
                p = stack.pop()
                pix.append(p)
                x = p % w
                for q in (p - w, p + w, p - 1 if x else -1, p + 1 if x < w - 1 else -1):
                    if 0 <= q < w * h and mask[q] and not seen[q]:
                        seen[q] = 1
                        stack.append(q)
            out.append(pix)
    out.sort(key=len, reverse=True)
    return out


def _ink_fraction(im, mask):
    """Number of work-size pixels in marker-pen colours (strong red / green / blue strokes, or a
    solid black stroke). Only meaningful on H&E: eosin pink and haematoxylin purple are excluded by
    hue. A pen ring is 1-2 pixels wide at this size, so coloured pixels are counted as they are
    (400 random H&E of a breast series: 98 % had 0-4 such pixels, a small red ring had 33)."""
    hsv = im.convert("HSV")
    h, s, v = hsv.split()
    strong = s.point(lambda x: 255 if x >= 120 else 0)
    not_he = h.point(lambda x: 0 if 180 <= x <= 248 else 255)       # H&E hues: purple .. pink
    colour = _hsum(ImageChops.darker(strong, not_he)) // 255
    black = ImageChops.darker(v.point(lambda x: 255 if x < 70 else 0), s.point(lambda x: 255 if x < 90 else 0))
    black = _hsum(black.filter(ImageFilter.MinFilter(3))) // 255      # strokes only, not specks of dirt
    return colour + black


def _make_sig(score, binm, comps, gw, gh):
    """Signature from the chosen components (lists of grid pixel indices); (None, 0) if too little tissue."""
    w, h = score.size
    keep_px = bytearray(gw * gh)
    for c in comps:
        for p in c:
            keep_px[p] = 255
    keep = Image.frombytes("L", (gw, gh), bytes(keep_px)).resize((w, h), Image.NEAREST)
    binm = ImageChops.darker(binm, keep)
    area = _hsum(binm) / 255.0
    if area < 0.004 * w * h:
        return None, 0.0
    data = binm.resize((gw, gh), Image.BOX).tobytes()
    sx = sy = sw = 0.0
    for i, v in enumerate(data):
        if v:
            sx += v * (i % gw + 0.5)
            sy += v * (i // gw + 0.5)
            sw += v
    cx, cy = sx / sw * w / gw, sy / sw * h / gh
    r2 = 0.0
    for i, v in enumerate(data):
        if v:
            dx = (i % gw + 0.5) * w / gw - cx
            dy = (i // gw + 0.5) * h / gh - cy
            r2 += v * (dx * dx + dy * dy)
    k = (math.sqrt(r2 / sw) or 1.0) / (N * 0.20)          # source pixels per signature pixel
    aff = (k, 0, cx - k * N / 2, 0, k, cy - k * N / 2)
    m = binm.transform((N, N), Image.AFFINE, aff, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    dens = ImageChops.darker(score, binm)
    hd = dens.histogram(binm)
    tot, acc, top = sum(hd), 0, 255
    for v in range(256):
        acc += hd[v]
        if acc >= tot * 0.95:
            top = max(v, 4)
            break
    dens = dens.point(lambda v: min(255, v * 255 // top))
    dn = dens.transform((N, N), Image.AFFINE, aff, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
    # outline of the dense tissue (no fat / pale areas), in the same frame as m and d
    sc = score.filter(ImageFilter.GaussianBlur(2))
    hs = sc.histogram(binm)
    tis, acc, top = sum(hs), 0, 255
    for v in range(256):
        acc += hs[v]
        if acc >= tis * 0.9:
            top = v
            break
    lim = max(4, int(top * 0.35))
    core = ImageChops.darker(_grow(_grow(sc.point(lambda v: 255 if v >= lim else 0), -2), 2), binm)
    core = core.transform((N, N), Image.AFFINE, aff, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.0))
    return Sig(m, dn, core if _hsum(core) >= 255 * 8 else None), area / (w * h)


def signature(path, thr=3):
    """Return (sig, info). sig = Sig(mask, density), N x N 'L' images, centred on the tissue and scaled
    by its RMS radius, so two scans of the same section differ only by a rotation / mirror. None when
    no tissue is found.

    info["alts"] holds other readings of the same slide for when the first one fits nothing: without
    the pieces near the short edges of the glass (where control tissue is mounted), and the largest
    piece alone."""
    im, score = _tissue_score(path)
    w, h = score.size
    binm = score.point(lambda v: 255 if v >= thr else 0)
    binm = _grow(_grow(binm, -2), 2)
    # coverslip edges and pen crosses survive a small opening; keep only what is near a solid core
    binm = ImageChops.darker(binm, _grow(_grow(binm, -4), 8))
    gw, gh = max(1, round(w * GRID / max(w, h))), max(1, round(h * GRID / max(w, h)))
    small = binm.resize((gw, gh), Image.BOX)
    grown = small.filter(ImageFilter.MaxFilter(3)).point(lambda v: 255 if v >= 64 else 0)
    comps = _components(grown.tobytes(), gw, gh)
    info = {"frac": 0.0, "ncomp": 0, "ink": 0.0, "alts": []}
    if not comps:
        return None, info
    sm = small.tobytes()
    weights = [sum(sm[p] for p in c) / 255.0 for c in comps]
    big = max(weights)
    kept = [c for c, wt in zip(comps, weights) if wt > 0 and wt >= 0.12 * big]   # no debris
    sig, frac = _make_sig(score, binm, kept, gw, gh)
    if sig is None:
        return None, info
    if len(kept) > 1:
        main = comps[weights.index(big)]
        inner = [c for c in kept if c is main or not (max(p % gw for p in c) < 0.25 * gw
                                                      or min(p % gw for p in c) > 0.75 * gw)]
        for alt in (inner, [main]):
            if len(alt) < len(kept) and not any(alt == a[0] for a in info["alts"]):
                info["alts"].append((alt, None))
        info["alts"] = [x for x in (_make_sig(score, binm, alt, gw, gh)[0] for alt, _ in info["alts"]) if x]
    info.update(frac=frac, ncomp=len(kept), ink=_ink_fraction(im, binm))
    return sig, info


_RANGE = range(256)
_SQUARES = [v * v for v in range(256)]


def _hsum(im):
    """Sum of all pixel values of an 'L' image (histogram in C, 256 multiplications here)."""
    return sum(map(operator.mul, im.histogram(), _RANGE))


def _grow(im, n):
    """Dilate (n > 0) or erode (n < 0) by |n| pixels: max / min over a (2|n|+1)^2 square, edges clamped.

    Bit-identical to |n| passes of ImageFilter.MaxFilter(3) / MinFilter(3) (Pillow pads a rank filter
    by repeating the edge pixels), but done as a separable max / min of shifted crops of an
    edge-padded strip - a handful of memcpy-like C calls instead of Pillow's per-pixel sort, ~4x
    faster. Works for any 'L' image, not only binary masks."""
    if not n:
        return im
    k = abs(n)
    op = ImageChops.lighter if n > 0 else ImageChops.darker
    w, h = im.size
    # horizontal: pad left / right by k with the edge columns, then max / min of the 2k+1 shifts
    pad = Image.new(im.mode, (w + 2 * k, h))
    pad.paste(im, (k, 0))
    pad.paste(im.crop((0, 0, 1, h)).resize((k, h), Image.NEAREST), (0, 0))
    pad.paste(im.crop((w - 1, 0, w, h)).resize((k, h), Image.NEAREST), (w + k, 0))
    out = im
    for d in range(1, k + 1):
        out = op(op(out, pad.crop((k - d, 0, k - d + w, h))), pad.crop((k + d, 0, k + d + w, h)))
    # vertical, on the result
    pad = Image.new(im.mode, (w, h + 2 * k))
    pad.paste(out, (0, k))
    pad.paste(out.crop((0, 0, w, 1)).resize((w, k), Image.NEAREST), (0, 0))
    pad.paste(out.crop((0, h - 1, w, h)).resize((w, k), Image.NEAREST), (0, h + k))
    res = out
    for d in range(1, k + 1):
        res = op(op(res, pad.crop((0, k - d, w, k - d + h))), pad.crop((0, k + d, w, k + d + h)))
    return res


class Sig:
    """Tissue signature: outline mask + density picture (+ dense-tissue outline `c`, may be None), with
    the density's mean / deviation cached."""
    __slots__ = ("m", "d", "c", "mean", "std")

    def __init__(self, m, d, c=None):
        self.m, self.d, self.c = m, d, c
        h = d.histogram()
        n = d.size[0] * d.size[1]
        self.mean = sum(map(operator.mul, h, _RANGE)) / n
        var = sum(map(operator.mul, h, _SQUARES)) / n - self.mean ** 2     # same integer sum, in C
        self.std = math.sqrt(max(var, 0.0))


def _parts(a, b):
    """(outline overlap, density correlation, dense-outline overlap or None) of two signatures."""
    hi = _hsum(ImageChops.lighter(a.m, b.m))
    iou = _hsum(ImageChops.darker(a.m, b.m)) / hi if hi else 0.0
    ncc = 0.0
    if a.std >= 1 and b.std >= 1:
        eab = _hsum(ImageChops.multiply(a.d, b.d)) * 255.0 / (N * N)
        ncc = max(0.0, (eab - a.mean * b.mean) / (a.std * b.std))
    core = None
    if a.c is not None and b.c is not None:
        hi = _hsum(ImageChops.lighter(a.c, b.c))
        core = _hsum(ImageChops.darker(a.c, b.c)) / hi if hi else 0.0
    return iou, ncc, core


def _fit(p):
    """Same-tissue fit: half outline overlap, half density correlation."""
    return 0.5 * p[0] + 0.5 * p[1]


def _pose(p):
    """Pose fit (orientation decisions): adds the dense-tissue outline when both slides have one."""
    return _fit(p) if p[2] is None else W_OUTLINE * p[0] + W_DENSITY * p[1] + W_DENSE * p[2]


def similarity(a, b):
    """0..1: half outline overlap, half correlation of the dense / pale pattern inside the tissue."""
    return _fit(_parts(a, b))


def pose_similarity(a, b):
    return _pose(_parts(a, b))


def _tf(sig, flip, angle):
    m, d, c = sig.m, sig.d, sig.c
    if flip:
        m, d = ImageOps.mirror(m), ImageOps.mirror(d)
        c = ImageOps.mirror(c) if c is not None else None
    if angle:
        m, d = m.rotate(angle, Image.BILINEAR), d.rotate(angle, Image.BILINEAR)
        c = c.rotate(angle, Image.BILINEAR) if c is not None else None
    return Sig(m, d, c) if (flip or angle) else sig


def coarse_variants(sig):
    """The signature mirrored / rotated in 15 degree steps - computed once per slide, used against every H&E."""
    return {(flip, a): _tf(sig, flip, a) for flip in (False, True) for a in range(0, 360, 15)}


def match(ref, mov, variants=None):
    """How `mov` fits onto `ref`. angle = counter-clockwise degrees to turn `mov` (after a left-right
    mirror when flip) so that it lies like `ref`.

    Returns dict(score, angle, flip, identity, best, pose). On the same-tissue fit, as before: score /
    angle / flip are the cautious reading ("as scanned" and "not mirrored" win unless clearly worse) and
    best[flip] = (fit, angle) the raw optima. pose holds the orientation evidence on the pose fit (see
    W_DENSE): "id" as scanned, "top" = (flip, angle, pose fit) of the optimum, "second" = best pose fit
    of any clearly different pose (mirrored, or DISTINCT degrees away), "unflipped" = (pose fit, angle)
    of the best unmirrored pose. The refinement around the coarse optima follows the pose fit."""
    variants = variants or coarse_variants(mov)
    parts = {}
    for flip in (False, True):
        for a in range(0, 360, 15):
            parts[(flip, a)] = _parts(ref, variants[(flip, a)])
    for flip in (False, True):
        cands = sorted(((_pose(parts[(flip, a)]), a) for a in range(0, 360, 15)), reverse=True)
        for _, a0 in cands[:2]:
            for d in (-10, -5, 5, 10):
                a = (a0 + d) % 360
                if (flip, a) not in parts:
                    parts[(flip, a)] = _parts(ref, _tf(mov, flip, a))
    pose = {k: _pose(p) for k, p in parts.items()}
    fitv = {k: _fit(p) for k, p in parts.items()}
    best, pbest = {}, {}
    for flip in (False, True):
        k = max((k for k in fitv if k[0] == flip), key=fitv.get)
        best[flip] = (fitv[k], k[1])
        k = max((k for k in pose if k[0] == flip), key=pose.get)
        pbest[flip] = (pose[k], k[1])
    identity = fitv[(False, 0)]
    top = max(pose, key=pose.get)
    second = max((v for k, v in pose.items() if k[0] != top[0] or _angle_gap(k[1], top[1]) >= DISTINCT),
                 default=0.0)
    # cautious reading on the same-tissue fit (unchanged meaning for duplicate / unlike decisions)
    raw = max(best[False], best[True])
    if identity >= raw[0] - IDENTITY_SLACK:
        score, angle, flip = identity, 0, False
    elif best[False][0] >= best[True][0] - FLIP_SLACK:
        score, angle, flip = best[False][0], best[False][1], False
    else:
        score, angle, flip = best[True][0], best[True][1], True
    return {"score": score, "angle": _signed(angle), "flip": flip, "identity": identity, "best": best,
            "pose": {"id": pose[(False, 0)], "top": (top[0], _signed(top[1]), pose[top]), "second": second,
                     "unflipped": (pbest[False][0], _signed(pbest[False][1]))}}


def _signed(angle):
    angle %= 360
    return angle - 360 if angle > 180 else angle


def _angle_gap(a, b):
    return abs(_signed(a - b))


def _turned(flip, angle):
    return bool(flip) or abs(angle) >= MIN_TURN


def _clear_turn(m):
    """True when the H&E-H&E match m says, with confidence, that the two are turned copies."""
    if m["score"] < MATCH_OK or not _turned(m["flip"], m["angle"]) or not _turned(*_relation(m)):
        return False
    p = m["pose"]
    return p["top"][2] - p["second"] >= CLEAR_POSE or m["score"] - m["identity"] >= CLEAR_GAIN


def _relation(m):
    """(flip, angle) that turns one H&E onto a copy of itself: the pose optimum. Between two H&E
    sections fits are high (~0.9), so the optimum is reliable - unlike the cautious reading, which
    calls a mirrored copy of a near-symmetric section a 180 degree turn."""
    return m["pose"]["top"][0], m["pose"]["top"][1]


def block_orientation(ref_sig, stains, fits):
    """Decide the orientation of every stain of one H&E together.

    Sections stained in one batch usually lie the same way, and a single faint slide gives an unreliable
    angle. So: if two or more stains clearly ask for the same turn (VOTE_GAIN_P better than as scanned)
    and most stains' best pose agrees with it, that turn is applied to every stain it does not make worse. A turn only one slide asks for
    must beat "as scanned" by SOLO_GAIN_P and every clearly different pose by UNIQUE_P; when it beats
    "as scanned" but not the other poses, the slide is marked unsure (-> "check", not "rotate").

    Returns {name: dict(score, angle, flip, conf, unsure)}; conf is a short text for the note."""
    calls = {}
    for s in stains:
        p = fits[s["name"]]["pose"]
        f, a, v = p["top"]
        second = p["second"]
        if f and v - p["unflipped"][0] < FLIP_SLACK_P:
            # mirrored mounting is rare and a near-symmetric section fits mirrored almost as well:
            # take the best unmirrored pose, with the mirrored one as its competitor
            second, (v, a), f = v, p["unflipped"], False
        calls[s["name"]] = (f, a, v - p["id"], v - second, v)
    voters = [c for c in calls.values() if c[4] >= POSE_MIN]
    askers = [c for c in voters if _turned(c[0], c[1]) and c[2] >= VOTE_GAIN_P]
    batch, best_n = None, 0
    for f, a, *_ in askers:
        strong = sum(1 for f2, a2, *_ in askers if f2 == f and _angle_gap(a2, a) <= 15)
        if strong < 2:
            continue
        # the majority counts every stain whose best pose agrees, also with a small gain (faint stains)
        n = sum(1 for f2, a2, g2, *_ in voters if f2 == f and _angle_gap(a2, a) <= 15 and g2 > 0)
        if n > best_n:
            best_n, batch = n, (f, a)
    if batch is not None and best_n < max(2, (len(voters) + 1) // 2):
        batch = None
    out = {}
    for s in stains:
        m = fits[s["name"]]
        f, a, gain, margin, v = calls[s["name"]]
        res = {"score": m["identity"], "angle": 0, "flip": False, "conf": "", "unsure": False}
        if batch is not None:
            if f == batch[0] and _angle_gap(a, batch[1]) <= 15 and _turned(f, a):
                pf, ang = v, a
            else:
                ang = batch[1]
                pf = pose_similarity(ref_sig, _tf(s["sig"], batch[0], ang % 360))
            if pf >= m["pose"]["id"] + 0.02:
                res = {"score": similarity(ref_sig, _tf(s["sig"], batch[0], ang % 360)), "angle": ang,
                       "flip": batch[0], "conf": f"{best_n} stains agree", "unsure": False}
        elif _turned(f, a) and v >= POSE_MIN and gain >= SOLO_GAIN_P:
            sc = similarity(ref_sig, _tf(s["sig"], f, a % 360))
            if margin >= UNIQUE_P:
                res = {"score": sc, "angle": a, "flip": f, "unsure": False,
                       "conf": "this slide alone, " + ("clear" if margin >= 0.06 and gain >= 0.15 else "moderate")}
            else:
                res = {"score": sc, "angle": a, "flip": f, "unsure": True,
                       "conf": f"another pose fits almost as well (margin {margin:.2f})"}
        out[s["name"]] = res
    return out


# ----------------------------------------------------------------------------
# file names
# ----------------------------------------------------------------------------
def split_fields(name):
    stem = name
    for e in EXTS:
        if stem.lower().endswith(e):
            stem = stem[:-len(e)]
            break
    return [x.strip() for x in stem.split(",")]


def _is_dup_tag(x):
    return x.lower().startswith("dup") or x.lower().endswith("copy")


def describe(name):
    """(block key, stain, is_plain) - stain '' = H&E; is_plain = no dup / copy tag in the name."""
    f = split_fields(name)
    key = (f[0], f[1] if len(f) > 1 else "")
    stain = f[2] if len(f) > 2 else ""
    if _is_dup_tag(stain) or stain.startswith("-"):          # "S 1,H, - Copy.svs"
        stain = ""
    plain = not any(_is_dup_tag(x) or x.startswith("-") for x in f[2:])
    return key, stain, plain


_NEG_PAREN = re.compile(r"(?:[(\[{][^()\[\]{}]*|\w)-\s*[)\]}]?$")                  # "PD-L1(22C3-)", "PDL1(22C3-"
_NEG_WORD = re.compile(r"(?:^|[\s_(\[{])neg[a-z]{0,6}\.?(?:[\s_]*(?:ctrl|control|con))?[)\]}]?$", re.I)


def is_negative_control(name):
    """The name says this slide is the negative control of a stain: "ALK,neg", "ALK neg",
    "PD-L1(22C3-)", "PD-L1 22C3-" (its mate is "ALK" / "PD-L1(22C3+)"). A "-" only counts at the end, so
    "E-Cad", "Ki-67" or "CK5-6" are not meant."""
    f = split_fields(name)
    if len(f) < 3:
        return False
    return any(_NEG_PAREN.search(x) or _NEG_WORD.search(x) for x in f[2:])


def control_key(name):
    """Stain name without the control marker, to find the positive mate of a negative control."""
    stain = _NEG_WORD.sub("", split_fields(name)[2]) if len(split_fields(name)) > 2 else ""
    return stain_key(stain)


def stain_key(stain):
    return "".join(ch for ch in stain.lower() if ch.isalnum())


def thumb_path_for(folder, name, st=None):
    st = st or os.stat(os.path.join(folder, name))
    key = hashlib.md5(f"v2|{name}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:16]
    return os.path.join(folder, CACHE_DIR, key + "_t.jpg")


def angle_note(m, ref_name):
    """Text for the registration note, e.g. 'auto: rotate 180° to match "S 1,A,.svs" (fit 0.82)'."""
    parts = []
    if m["flip"]:
        parts.append("mirror left-right")
    a = m["angle"]
    if abs(a) == 180:
        parts.append("rotate 180°")
    elif a:
        parts.append(f"rotate {abs(a)}° {'counter-clockwise' if a > 0 else 'clockwise'}")
    return f"auto: {', then '.join(parts)} to match \"{ref_name}\" (fit {m['score']:.2f})"


# ----------------------------------------------------------------------------
# block-level decisions
# ----------------------------------------------------------------------------
def _decide_block(slides, out):
    """slides: dicts with name, stain, plain, sig, info, size. Appends Suggestion rows to out."""
    def add(s, action, reason, ref=None, m=None, note=""):
        out.append(Suggestion(file=s["name"], action=action, reason=reason, ref=ref["name"] if ref else "",
                              score=round(m["score"], 3) if m else "", angle=m["angle"] if m else "",
                              flip=int(m["flip"]) if m else "", note=note))

    live = []
    for s in slides:
        if s["size"] == 0:
            add(s, "move", "empty_file")
        elif is_negative_control(s["name"]):                   # by name only; takes no part in the rest
            k = control_key(s["name"])
            mate = next((o for o in slides if o is not s and o["stain"] and o["size"]
                         and not is_negative_control(o["name"]) and control_key(o["name"]) == k), None)
            add(s, "move", "negative_control", mate, note="" if mate else "no stained mate in this block")
        elif s["sig"] is None:
            add(s, "check", "no_tissue" if s["thumb"] else "no_thumbnail")
        else:
            live.append(s)
    hes = [s for s in live if s["stain"] == ""]
    stains = [s for s in live if s["stain"] != ""]
    if not hes:
        return
    fit = {}                                                   # (he name, slide name) -> match
    for s in live:
        readings = [s["sig"]] + (s["info"].get("alts", []) if s["stain"] else [])
        best = None
        for sig in readings:                                   # usually one; more if control tissue is suspected
            var = coarse_variants(sig)
            fits = {h["name"]: match(h["sig"], sig, var) for h in hes if h is not s}
            top = max((max(m["best"][False][0], m["best"][True][0]) for m in fits.values()), default=0.0)
            if best is None or top > best[0] + 0.03:
                best = (top, sig, fits)
            if best[0] >= MATCH_OK + 0.1:
                break
        s["sig"] = best[1]
        for hname, m in best[2].items():
            fit[(hname, s["name"])] = m

    def consensus(h):
        """Mean fit of the stains to this H&E; a fit that needs a turn counts TURN_COST less, so of two
        H&E sections the one scanned in the same position as the stains becomes the reference."""
        vals = sorted(max(m["identity"], max(m["best"][False][0], m["best"][True][0]) - TURN_COST)
                      for m in (fit[(h["name"], s["name"])] for s in stains))
        if not vals:
            return 0.0
        vals = vals[len(vals) // 4:] or vals                   # ignore the worst quarter (odd stains)
        return sum(vals) / len(vals)

    # H&E sections that are turned copies of each other: which one lies like the stains? Summed over the
    # stains of the block, the as-scanned fit tells them apart reliably (benchmark: 97-100 % of blocks,
    # also for round tissue) even where single stains disagree (a stain pattern such as an ER-positive rim
    # can favour the wrong copy). The H&E that lie like the winner (not turned against it) rank first.
    def rel_turned(h, g):
        return _clear_turn(fit[(h["name"], g["name"])])

    lead = set()
    if any(rel_turned(h, g) for h in hes for g in hes if g is not h):
        judges = [s for s in stains if not stain_key(s["stain"]).startswith(PARTIAL_STAINS)]
        if len(judges) >= 2:
            total = {h["name"]: sum(fit[(h["name"], s["name"])]["identity"] for s in judges) for h in hes}
            win = max(hes, key=lambda h: total[h["name"]])
            rivals = [g for g in hes if g is not win and rel_turned(win, g)]
            if rivals and total[win["name"]] - max(total[g["name"]] for g in rivals) >= TWIN_MARGIN * len(judges):
                lead = {h["name"] for h in hes if h is win or not rel_turned(win, h)}

    def rank(h):
        # an H&E with pen marks is never the reference while one without exists; then the H&E the stains
        # lie like; near-equal fits (within ~0.04) are a tie: then the name without "dup"
        return (h["info"]["ink"] < INK_PIXELS, h["name"] in lead, round(consensus(h) / 0.04), h["plain"],
                -len(h["name"]))

    hes.sort(key=rank, reverse=True)
    rows, final, ref = [], {}, hes[0]
    note = ""
    for attempt in (0, 1):
        rows, final = [], {}
        _place(hes, stains, fit, rows, final, lead)
        ref = hes[0]
        # consistency: if most stains that clearly need a turn need the very turn that relates the reference
        # to one of its turned copies, the stains lie like that copy - it is the better reference.
        twin = _better_twin(ref, hes, stains, fit, final) if attempt == 0 and not lead else None
        if twin is None:
            break
        hes.remove(twin)
        hes.insert(0, twin)
        note = f"; stains lie like this copy (not like \"{ref['name']}\")"
    if not lead and any(rel_turned(hes[0], g) for g in hes[1:]) and not note:
        note = "; turned H&E copies that the stains cannot tell apart - chosen by name"
    rows.insert(0, Suggestion(file=hes[0]["name"], action="ref", reason="reference_he", ref="", score="", angle="",
                              flip="", note=(f"mean fit to stains {consensus(hes[0]):.2f}" if stains else "") + note))
    out.extend(rows)


def _row(s, action, reason, ref=None, m=None, note=""):
    return Suggestion(file=s["name"], action=action, reason=reason, ref=ref["name"] if ref else "",
                      score=round(m["score"], 3) if m else "", angle=m["angle"] if m else "",
                      flip=int(m["flip"]) if m else "", note=note)


def _better_twin(ref, hes, stains, fit, final):
    """A turned copy of `ref` that most clearly turned stains actually lie like, or None. Never one with
    pen marks in place of a clean reference."""
    judged = [s for s in stains if not stain_key(s["stain"]).startswith(PARTIAL_STAINS) and s["name"] in final]
    turned = [final[s["name"]] for s in judged if not final[s["name"]].get("unsure")
              and _turned(final[s["name"]]["flip"], final[s["name"]]["angle"])]
    for g in hes[1:]:
        rel = fit[(ref["name"], g["name"])]
        if not _clear_turn(rel):
            continue
        if g["info"]["ink"] >= INK_PIXELS > ref["info"]["ink"]:
            continue
        rf, ra = _relation(rel)
        same = [m for m in turned if m["flip"] == rf and _angle_gap(m["angle"], ra) <= 20]
        if len(same) >= 2 and len(same) * 2 >= len(judged):
            return g
    return None


def _place(hes, stains, fit, rows, final, lead=()):
    """With hes[0] as the reference: the other H&E (duplicate / own set / differs) and every stain
    (orientation, duplicates, unlike). Rows go to `rows`, per-stain orientation results to `final`.
    lead: names of the H&E the stains as a whole lie like (empty = undecided)."""
    ref = hes[0]
    # orientation template: when the stains as a whole lie like a group of H&E copies that includes the
    # reference, their poses are measured on the copy of that group they fit best (the reference may have
    # been chosen for having no pen marks, and its outline may be the worse one)
    template = ref
    if lead and ref["name"] in lead:
        judges = [s for s in stains if not stain_key(s["stain"]).startswith(PARTIAL_STAINS)]
        template = max((h for h in hes if h["name"] in lead),
                       key=lambda h: (sum(fit[(h["name"], s["name"])]["identity"] for s in judges), h is ref))

    def he_turn(h):
        """How H&E h lies relative to the reference, for its row: a clear turn (directly or through the
        template), else - when the stains decided the group - "as scanned" (unclear turns are not reported)."""
        m = fit[(ref["name"], h["name"])]
        if not lead or _clear_turn(m):
            return m
        if template is not ref and template is not h and _clear_turn(fit[(template["name"], h["name"])]):
            return dict(fit[(template["name"], h["name"])], score=m["score"])
        return dict(m, angle=0, flip=False)

    # a second H&E that is a different section AND is the better partner for 2+ stains = its own set
    owner = {s["name"]: ref for s in stains}
    for h in hes[1:]:
        m = fit[(ref["name"], h["name"])]
        if m["score"] >= MATCH_OK:
            rows.append(_row(h, "move", "duplicate_he", ref, he_turn(h),
                             note="pen mark" if h["info"]["ink"] >= INK_PIXELS else ""))
            continue
        mine = [s for s in stains
                if fit[(h["name"], s["name"])]["score"] >= MATCH_OK
                and fit[(h["name"], s["name"])]["score"] >= fit[(ref["name"], s["name"])]["score"] + SET_MARGIN]
        if len(mine) >= 2:
            rows.append(_row(h, "ref", "second_set", ref, m,
                             note="other section with its own stains: " + "; ".join(x["name"] for x in mine)))
            for s in mine:
                owner[s["name"]] = h
        else:
            rows.append(_row(h, "move", "he_differs", ref, m))

    # a stain that lies like another H&E which is a turned copy of the reference takes over the turn
    # between the two H&E (measured reliably, fit ~0.9) instead of estimating a free angle of its own.
    # When the block as a whole lies like the reference, a stain must say so clearly on its own
    # (LIKE_MARGIN); when it lies like a turned copy (the reference was chosen for having no pen marks),
    # each stain just picks the copy it fits better as scanned.
    block_like = bool(lead) and ref["name"] not in lead
    like = {}
    for h in hes[1:]:
        rel = fit[(ref["name"], h["name"])]
        if not _clear_turn(rel):
            continue
        for s in stains:
            if owner[s["name"]] is not ref or stain_key(s["stain"]).startswith(PARTIAL_STAINS):
                continue
            mr, mh = fit[(ref["name"], s["name"])], fit[(h["name"], s["name"])]
            need = 0.0 if (block_like and h["name"] in lead) else LIKE_MARGIN
            if (mh["identity"] >= mr["identity"] + need and mh["pose"]["id"] >= mh["pose"]["top"][2] - 0.03
                    and (s["name"] not in like or mh["identity"] > like[s["name"]][1])):
                like[s["name"]] = (h, mh["identity"], rel)
    for name, (h, _, rel) in like.items():
        s = next(x for x in stains if x["name"] == name)
        rf, ra = _relation(rel)
        final[name] = {"score": similarity(ref["sig"], _tf(s["sig"], rf, ra % 360)),
                       "angle": ra, "flip": rf, "unsure": False,
                       "conf": f'lies like "{h["name"]}" (H&E turn, fit {rel["score"]:.2f})'}

    # the others: orientation per H&E (block vote); duplicates of one stain -> keep the best fit
    for h in hes:
        mine = [s for s in stains if owner[s["name"]] is h and s["name"] not in like]
        if mine:
            t = template if h is ref else h
            res = block_orientation(t["sig"], mine, {s["name"]: fit[(t["name"], s["name"])] for s in mine})
            if t is not h:
                for r in res.values():
                    if r.get("conf"):
                        r["conf"] += f' (measured on "{t["name"]}", which lies like the reference)'
            final.update(res)
    by_stain = {}
    for s in stains:
        by_stain.setdefault((owner[s["name"]]["name"], stain_key(s["stain"])), []).append(s)
    for (_, skey), group in by_stain.items():
        group.sort(key=lambda s: (final[s["name"]]["score"], s["plain"]), reverse=True)
        partial = skey.startswith(PARTIAL_STAINS)
        for i, s in enumerate(group):
            h, m = owner[s["name"]], final[s["name"]]
            if i > 0:
                rows.append(_row(s, "move", "duplicate_stain", group[0], m))
            elif partial:
                continue
            elif m["score"] < MATCH_LOW:
                rows.append(_row(s, "check", "unlike_he", h, m))
            elif m.get("unsure"):
                rows.append(_row(s, "check", "orientation_unsure", h, m,
                                 note=angle_note(m, h["name"]).replace("auto:", "auto (unsure):", 1) + f"; {m['conf']}"))
            elif m["angle"] or m["flip"]:
                rows.append(_row(s, "reg", "rotated", h, m,
                                 note=angle_note(m, h["name"]) + (f"; {m['conf']}" if m.get("conf") else "")))


# ----------------------------------------------------------------------------
# signature cache: one small file per slide, so a re-run (e.g. after a threshold change) skips the
# image work. Keyed by the thumbnail (whose name already encodes slide name / size / mtime) and by a
# version that changes by itself whenever signature() or anything it uses changes - see
# signature_version(). A missing, stale or unreadable entry is simply recomputed.
# ----------------------------------------------------------------------------
SIG_MAGIC = b"WSISIG1\n"
SIG_EXT = ".sig"
_sig_version = None


def _hash_code(h, code, seen_globals, pending):
    h.update(code.co_code)
    h.update(repr(code.co_names).encode())
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            _hash_code(h, c, seen_globals, pending)
        elif isinstance(c, frozenset):                 # set order depends on the hash seed
            h.update(repr(sorted(map(repr, c))).encode())
        else:
            h.update(repr(c).encode())
    for name in code.co_names:                         # globals it may use: follow them
        if name not in seen_globals:
            seen_globals.add(name)
            pending.append(name)


def signature_version():
    """12 hex digits identifying what signature() computes: the byte code of signature() and of every
    function / class / constant of this module it reaches, plus the Pillow and Python versions. A
    change to a threshold used only by the decisions (MATCH_OK, ...) keeps the version, so cached
    signatures stay valid; a change to WORK, GRID, N or to the signature code invalidates them."""
    global _sig_version
    if _sig_version is None:
        import PIL
        g = globals()
        h = hashlib.sha256(SIG_MAGIC + f"{PIL.__version__}|{sys.version_info[:2]}".encode())
        seen, pending = {"signature"}, ["signature"]
        while pending:
            name = pending.pop(0)
            obj = g.get(name)
            if isinstance(obj, types.FunctionType) and obj.__module__ == __name__:
                h.update(b"F" + name.encode())
                _hash_code(h, obj.__code__, seen, pending)
            elif isinstance(obj, type) and obj.__module__ == __name__:
                h.update(b"C" + name.encode())
                for k in sorted(vars(obj)):
                    v = vars(obj)[k]
                    if isinstance(v, types.FunctionType):
                        _hash_code(h, v.__code__, seen, pending)
                    elif isinstance(v, (int, float, str, bytes, tuple)):
                        h.update(f"{k}={v!r}".encode())
            elif isinstance(obj, (bool, int, float, str, bytes, tuple, range)):
                h.update(f"{name}={obj!r}".encode())
            elif isinstance(obj, list) and all(isinstance(x, (int, float, str)) for x in obj):
                h.update(f"{name}={obj!r}".encode())
        _sig_version = h.hexdigest()[:12]
    return _sig_version


def _enc(obj, blobs):
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    if isinstance(obj, Image.Image):
        blobs.append(obj.tobytes())
        return {"$img": [len(blobs) - 1, obj.mode, obj.size[0], obj.size[1]]}
    if isinstance(obj, Sig):
        return {"$sig": [_enc(obj.m, blobs), _enc(obj.d, blobs), _enc(obj.c, blobs)]}
    if isinstance(obj, list):
        return [_enc(x, blobs) for x in obj]
    if isinstance(obj, tuple):
        return {"$tup": [_enc(x, blobs) for x in obj]}
    if isinstance(obj, dict) and all(isinstance(k, str) for k in obj):
        return {"$dict": {k: _enc(v, blobs) for k, v in obj.items()}}
    raise TypeError(f"cannot cache {type(obj).__name__}")


def _dec(obj, blobs):
    if isinstance(obj, list):
        return [_dec(x, blobs) for x in obj]
    if not isinstance(obj, dict):
        return obj
    if "$img" in obj:
        i, mode, w, h = obj["$img"]
        return Image.frombytes(mode, (w, h), blobs[i])
    if "$sig" in obj:
        return Sig(*(_dec(x, blobs) for x in obj["$sig"]))
    if "$tup" in obj:
        return tuple(_dec(x, blobs) for x in obj["$tup"])
    return {k: _dec(v, blobs) for k, v in obj["$dict"].items()}


def _sig_cache_file(cache_dir, thumb, st, ver):
    key = hashlib.md5(f"{os.path.basename(thumb)}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest()[:20]
    return os.path.join(cache_dir, f"{key}_{ver}{SIG_EXT}")


def _sig_load(path):
    with open(path, "rb") as f:
        raw = f.read()
    if not raw.startswith(SIG_MAGIC):
        raise ValueError("not a signature cache file")
    n = int.from_bytes(raw[len(SIG_MAGIC):len(SIG_MAGIC) + 4], "little")
    head = json.loads(raw[len(SIG_MAGIC) + 4:len(SIG_MAGIC) + 4 + n].decode("utf-8"))
    data = zlib.decompress(raw[len(SIG_MAGIC) + 4 + n:])
    blobs, pos = [], 0
    for ln in head["blobs"]:
        blobs.append(data[pos:pos + ln])
        pos += ln
    return _dec(head["sig"], blobs), _dec(head["info"], blobs)


def _sig_save(path, sig, info):
    blobs = []
    head = json.dumps({"sig": _enc(sig, blobs), "info": _enc(info, blobs),
                       "blobs": [len(b) for b in blobs]}, separators=(",", ":")).encode("utf-8")
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "wb") as f:
        f.write(SIG_MAGIC + len(head).to_bytes(4, "little") + head + zlib.compress(b"".join(blobs), 6))
    os.replace(tmp, path)


def cached_signature(thumb, cache_dir=None, ver=None):
    """signature(thumb), read from / written to `cache_dir` when one is given. Cache problems
    (read-only folder, damaged file, a format the current code cannot rebuild) only cost the cache."""
    if not cache_dir:
        return signature(thumb)
    try:
        path = _sig_cache_file(cache_dir, thumb, os.stat(thumb), ver or signature_version())
    except OSError:
        return signature(thumb)
    if os.path.exists(path):
        try:
            return _sig_load(path)
        except Exception:  # noqa - stale / damaged entry: recompute and overwrite
            pass
    sig, info = signature(thumb)
    try:
        _sig_save(path, sig, info)
    except (OSError, TypeError, ValueError):
        pass
    return sig, info


def prune_sig_cache(cache_dir, ver=None):
    """Delete cache files written by other versions of the signature code. Returns how many."""
    ver = ver or signature_version()
    n = 0
    try:
        names = os.listdir(cache_dir)
    except OSError:
        return 0
    for f in names:
        if f.endswith(SIG_EXT) and not f.endswith(f"_{ver}{SIG_EXT}"):
            try:
                os.remove(os.path.join(cache_dir, f))
                n += 1
            except OSError:
                pass
    return n


# ----------------------------------------------------------------------------
# running a folder: blocks are independent, so they go to a pool of processes
# ----------------------------------------------------------------------------
# A frozen (PyInstaller) program starts its worker processes by running its own .exe again; that is
# only safe once its entry point calls multiprocessing.freeze_support() first thing. The app sets
# this to True right after doing so; until then a frozen build analyses in-process.
FROZEN_POOL_OK = False
POOL_MIN = 64           # fewer slides than this: not worth starting processes
MAX_WORKERS = 61        # ProcessPoolExecutor limit on Windows
DEFAULT_MAX_WORKERS = 16  # default cap: ~2x slower than 55 workers on 56 threads, far less memory


def default_workers():
    return max(1, min((os.cpu_count() or 2) - 1, DEFAULT_MAX_WORKERS, MAX_WORKERS))


def _analyse_block(group, cache_dir=None, ver=None):
    out = []
    for s in group:
        s["sig"], s["info"] = None, {"ink": 0.0}
        if s["size"] and s["thumb"] and os.path.exists(s["thumb"]):
            try:
                s["sig"], s["info"] = cached_signature(s["thumb"], cache_dir, ver)
            except Exception:  # noqa - an unreadable thumbnail is simply "cannot judge"
                s["thumb"] = None
        else:
            s["thumb"] = None
    try:
        _decide_block(group, out)
    except Exception as e:  # noqa - one odd block must not stop the whole run
        out = [Suggestion(file=group[0]["name"], action="check", reason="analysis_error", ref="", score="",
                          angle="", flip="", note=f"{type(e).__name__}: {e}")]
    return out


def _run_chunk(groups, cache_dir=None, ver=None):
    """Worker-process entry: rows of each block, in order."""
    return [_analyse_block(g, cache_dir, ver) for g in groups]


def _chunks(groups, workers):
    """Consecutive runs of whole blocks, ~4 per worker, 8 .. 64 slides each."""
    total = sum(len(g) for g in groups)
    target = max(8, min(64, total // max(1, workers * 4)))
    out, cur, n = [], [], 0
    for g in groups:
        cur.append(g)
        n += len(g)
        if n >= target:
            out.append(cur)
            cur, n = [], 0
    if cur:
        out.append(cur)
    return out


def analyse(slides, progress=None, cancelled=None, workers=None, cache_dir=None):
    """slides: iterable of (name, thumbnail path or None, size in bytes). Returns a list of Suggestion,
    in the same order whatever the number of workers.

    progress(done, total) is called now and then and cancelled() -> True stops early (returns None);
    both are called from the calling thread (e.g. the GUI's worker thread), several times a second.
    workers: processes (None = one per CPU core but one; 1 = in this process). cache_dir: folder
    for the per-slide signature cache (None = no cache)."""
    blocks = {}
    for name, thumb, size in slides:
        key, stain, plain = describe(name)
        blocks.setdefault(key, []).append({"name": name, "thumb": thumb, "size": size, "stain": stain, "plain": plain})
    groups = [blocks[k] for k in sorted(blocks)]
    total = sum(len(g) for g in groups)
    ver = None
    if cache_dir:
        try:
            os.makedirs(cache_dir, exist_ok=True)
            ver = signature_version()
        except OSError:
            cache_dir = None
    workers = workers or default_workers()
    chunks = _chunks(groups, workers)
    results = [None] * len(chunks)
    done = 0

    pool = None
    if workers > 1 and total >= POOL_MIN and len(chunks) > 1 and (FROZEN_POOL_OK or not getattr(sys, "frozen", False)):
        try:
            pool = ProcessPoolExecutor(max_workers=min(workers, len(chunks)),
                                       mp_context=multiprocessing.get_context("spawn"))
        except (OSError, ValueError, ImportError, NotImplementedError):
            pool = None
    if pool is not None:
        try:
            futs = {pool.submit(_run_chunk, c, cache_dir, ver): i for i, c in enumerate(chunks)}
            pending = set(futs)
            while pending:
                if cancelled and cancelled():
                    return None
                finished, pending = wait(pending, timeout=0.2, return_when=FIRST_COMPLETED)
                for f in finished:
                    i = futs[f]
                    try:
                        results[i] = f.result()
                    except Exception:  # noqa - worker died (BrokenProcessPool, MemoryError...): redo here
                        results[i] = None
                    done += sum(len(g) for g in chunks[i])
                if finished and progress:
                    progress(done, total)
        finally:
            pool.shutdown(wait=False, cancel_futures=True)
    for i, c in enumerate(chunks):                 # no pool, or chunks a worker could not finish
        if results[i] is None:
            if cancelled and cancelled():
                return None
            results[i] = _run_chunk(c, cache_dir, ver)
            if pool is None:
                done += sum(len(g) for g in c)
                if progress:
                    progress(done, total)
    if cache_dir:
        prune_sig_cache(cache_dir, ver)
    return [row for chunk in results for rows in chunk for row in rows]


def write_csv(path, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    os.replace(tmp, path)


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [Suggestion(r) for r in csv.DictReader(f)]


def scan_folder(folder):
    rows = []
    for e in os.scandir(folder):
        if e.is_file() and e.name.lower().endswith(EXTS):
            st = e.stat()
            t = thumb_path_for(folder, e.name, st)
            rows.append((e.name, t if os.path.exists(t) else None, st.st_size))
    return rows


def main(argv):
    """python auto_suggest.py <folder> [--out csv] [--limit n] [--workers n] [--cache dir]"""
    if len(argv) < 2:
        print(__doc__)
        return 2
    folder = argv[1]

    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default

    out = opt("--out", os.path.join(folder, CSV_NAME))
    slides = scan_folder(folder)
    if "--limit" in argv:
        slides = sorted(slides)[:int(opt("--limit"))]
    workers = int(opt("--workers", 0)) or None
    cache_dir = opt("--cache")
    t0 = time.time()

    def progress(done, total):
        print(f"\r{done}/{total}  {time.time() - t0:.0f}s", end="", file=sys.stderr)

    rows = analyse(slides, progress, workers=workers, cache_dir=cache_dir)
    print(file=sys.stderr)
    write_csv(out, rows)
    count = {}
    for r in rows:
        count[(r["action"], r["reason"])] = count.get((r["action"], r["reason"]), 0) + 1
    for k in sorted(count):
        print(f"{count[k]:6d}  {k[0]:5s} {k[1]}")
    print(f"{len(slides)} slides -> {out}  ({time.time() - t0:.1f}s, workers={workers or default_workers()}, "
          f"cache={cache_dir or 'off'})")
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main(sys.argv))
