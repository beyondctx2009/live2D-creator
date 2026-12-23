"""Cut parts along their drawn outline and paint what they were hiding.

usage: cutout.py plan.json output-folder

Rough polygons are enough. Each border is moved to the nearest drawn line, the
front part keeps the whole line, and the artwork behind it is continued into the
hole so the part can swing. Parts are listed front to back. See references/cloth.md.
Requires Pillow, NumPy and SciPy. Existing output is never replaced.
"""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree


def luma(a):
    return a[..., :3] @ [.299, .587, .114]


def polygon(shapes, box, k):
    """Rasterise polygons given in plan units into a boolean crop."""
    x0, y0, x1, y1 = box
    im = Image.new('L', (x1 - x0, y1 - y0))
    d = ImageDraw.Draw(im)
    for s in shapes:
        d.polygon([(x * k - x0, y * k - y0) for x, y in s], fill=1)
    return np.asarray(im).astype(bool)


def snap_mask(rgba, rough, snap, line):
    """Let the inside and the outside grow towards each other. They meet on the drawn line."""
    dark = nd.gaussian_filter(255 - luma(rgba) * (rgba[..., 3] / 255), .8)
    clear = rgba[..., 3] < 40
    depth = nd.distance_transform_edt(rough)
    spine = (depth >= nd.maximum_filter(depth, 5) - .01) & (depth > 1.5)
    inner = (depth > snap) | spine
    outer = nd.distance_transform_edt(~rough) > snap
    ridge = dark - nd.minimum_filter(dark, int(4 * snap) | 1)
    # A line is expensive to cross, so the two fronts meet on it.
    cost = 1 + (ridge / 24.) ** 2
    cost[clear] = 1 + (ridge.max() / 24.) ** 2 if clear.any() else 1
    band = ~inner & ~outer
    near = nd.binary_dilation(band, np.ones((3, 3))) & ~band
    use = band | near
    ids = np.full(use.shape, -1)
    ids[use] = np.arange(use.sum())
    rows, cols, w = [], [], []
    for dy, dx, step in ((0, 1, 1), (1, 0, 1), (1, 1, 2 ** .5), (1, -1, 2 ** .5)):
        a = (slice(0, use.shape[0] - dy), slice(max(0, -dx), use.shape[1] - max(0, dx)))
        b = (slice(dy, None), slice(max(0, dx), use.shape[1] + min(0, dx)))
        ok = use[a] & use[b]
        rows.append(ids[a][ok]); cols.append(ids[b][ok]); w.append(step * (cost[a][ok] + cost[b][ok]) / 2)
    n = int(use.sum())
    graph = coo_matrix((np.concatenate(w), (np.concatenate(rows), np.concatenate(cols))), (n, n)).tocsr()
    seeds = [ids[near & m] for m in (inner, outer)]
    reach = [dijkstra(graph, directed=False, indices=s, min_only=True) if len(s) else np.full(n, np.inf) for s in seeds]
    mask = inner.copy()
    mask[use] = np.where(near[use], inner[use], reach[0] < reach[1])
    # The front part owns the full width of its outline.
    peak = nd.maximum_filter(ridge, int(2 * line) | 1)
    ink = (ridge > .45 * peak) & (ridge > 38) & ~clear
    reachable = nd.distance_transform_edt(~rough) <= snap + line
    for _ in range(int(round(line))):
        mask |= nd.binary_dilation(mask) & ink & reachable
    # Shading beyond the outline belongs to the surface behind.
    wall = nd.gaussian_filter(ridge, .5) > 60
    lab, n = nd.label((mask & ~wall) | inner)
    held = np.isin(lab, np.unique(lab[inner])[1:] if (lab[inner] == 0).any() else np.unique(lab[inner]))
    for _ in range(int(round(2.5 * line))):
        held |= nd.binary_dilation(held, np.ones((3, 3))) & mask & (wall | ink)
    mask = nd.binary_fill_holes(held | inner)
    # Drop stubs of neighbouring lines and settle the contour.
    mask = nd.gaussian_filter(mask.astype(float), max(.8, line * .45)) > .5
    lab, n = nd.label(mask)
    if n > 1:
        size = np.bincount(lab.ravel()); size[0] = 0
        mask = np.isin(lab, np.nonzero(size > .04 * size.max())[0])
    return mask & ~clear


def matte(mask, rgba, behind):
    """Solve the border pixels so that part over background gives back the original drawing."""
    core = nd.binary_erosion(mask, iterations=2)
    if not core.any():
        core = mask
    dist, i = nd.distance_transform_edt(~core, return_indices=True)
    front = np.where(core[..., None], rgba[..., :3], rgba[..., :3][tuple(i)])
    guess = np.clip(nd.gaussian_filter(mask.astype(float), .8), 0, 1)
    gap = front - behind[..., :3]
    size = (gap ** 2).sum(-1)
    solved = np.clip(((rgba[..., :3] - behind[..., :3]) * gap).sum(-1) / np.maximum(size, 1), 0, 1)
    trust = np.clip((np.sqrt(size) - 30) / 60, 0, 1) * (behind[..., 3] > 200)
    a = guess * (1 - trust) + solved * trust
    limit = np.clip(4.2 - dist, 0, 1)
    a = np.where(core, 1, np.minimum(a, np.where(mask, 1, guess * 2.2)) * limit)
    return np.dstack([front, a * rgba[..., 3]])


def settle(layer, under, target, area, mask, soft, floor=3):
    """Give a part its cast shadow and edge remainder as thin colour, so the rest pose equals the drawing."""
    solid = area & (under[..., 3] > 250) & (target[..., 3] > 250)
    a = layer[..., 3] / 255; t, u = target[..., :3], under[..., :3]
    off = np.abs(layer[..., :3] * a[..., None] + u * (1 - a[..., None]) - t).max(-1)
    d = t - u
    least = np.where(d < 0, -d / np.maximum(u, 1), d / np.maximum(255 - u, 1)).max(-1)
    # A shadow only darkens. Brighter remains are kept just at the outline.
    away = nd.distance_transform_edt(~mask); dark = d.mean(-1) < 0
    use = solid & np.where(dark, off > floor, (off > 14) & (away < 2.5))
    # Real colour keeps its strength. A little headroom keeps the tint from becoming harsh.
    new = np.clip(np.maximum(a, np.minimum(1, least * 1.15 + .01)), 0, 1)
    out = layer.copy()
    out[use, :3] = np.clip(u + d / np.maximum(new, 1e-3)[..., None], 0, 255)[use]
    fade = np.where(away < soft * 1.2, 1, np.clip(nd.distance_transform_edt(area | mask) / max(soft, 1), 0, 1))
    out[use, 3] = (new * fade)[use] * 255
    clear = area & (under[..., 3] < 5) & (layer[..., 3] < target[..., 3])
    out[clear] = target[clear]
    return out


def register(source, plate, box, block=128, rounds=3):
    """Generated pictures are often stretched or cropped a little. Fit scale and shift on the unchanged areas."""
    box = np.array(box, float); white = np.full(source.shape, 255.); whole = luma(over(source, white)); rng = np.random.default_rng(3); left = np.inf
    for _ in range(rounds):
        w, h = int(round(box[2] - box[0])), int(round(box[3] - box[1])); x0, y0 = int(round(box[0])), int(round(box[1]))
        im = np.asarray(plate.convert('L').resize((w, h), Image.LANCZOS)).astype(float); win = np.hanning(block)[:, None] * np.hanning(block); got = []
        for y in range(0, h - block, block // 2):
            for x in range(0, w - block, block // 2):
                X, Y = x + x0, y + y0
                if X < 0 or Y < 0 or X + block > whole.shape[1] or Y + block > whole.shape[0]:
                    continue
                a, b = whole[Y:Y + block, X:X + block], im[y:y + block, x:x + block]
                if a.std() < 9 or b.std() < 9:
                    continue
                f = np.fft.fft2((a - a.mean()) * win) * np.conj(np.fft.fft2((b - b.mean()) * win))
                c = nd.gaussian_filter(np.fft.ifft2(f / (np.abs(f) + 1e-3 * np.abs(f).max())).real, 1, mode='wrap')
                i = np.unravel_index(c.argmax(), c.shape); d = [(v + block // 2) % block - block // 2 for v in i]
                got.append((x + block / 2, y + block / 2, d[1], d[0], c.max()))
        got = np.array(got)
        if len(got) < 6:
            break
        fits = []
        for pos, off in ((0, 2), (1, 3)):
            best = None
            for _ in range(500):
                i, j = rng.choice(len(got), 2, False)
                if abs(got[i, pos] - got[j, pos]) < block:
                    continue
                m = (got[i, off] - got[j, off]) / (got[i, pos] - got[j, pos]); c0 = got[i, off] - m * got[i, pos]
                if abs(m) > .15:
                    continue
                ok = np.abs(got[:, off] - m * got[:, pos] - c0) < 2; score = got[ok, 4].sum()
                if best is None or score > best[0]:
                    best = score, ok
            if best is None or best[1].sum() < 5:
                return box, np.inf, 0
            ok = best[1]; m, c0 = np.polyfit(got[ok, pos], got[ok, off], 1); fits.append((m, c0, ok))
        (mx, cx, okx), (my, cy, oky) = fits
        # Plate point q shows source point q + m q + c.
        box = np.array([box[0] + cx, box[1] + cy, box[0] + cx + w * (1 + mx), box[1] + cy + h * (1 + my)])
        left = max(np.abs(np.polyval((mx, cx), [0, w])).max(), np.abs(np.polyval((my, cy), [0, h])).max()); share = (okx & oky).mean()
        if left < .6:
            break
    return box, left, share


def load_plate(info, folder, k, source):
    """A plate is the same picture with the front parts removed, painted or generated over the original."""
    im = Image.open(folder / info['image']).convert('RGBA'); b = [int(round(v * k)) for v in info['box']]
    if info.get('register', True):
        fit, left, share = register(source, im, b)
        print(info['image'], 'moved', np.round((fit - b) / k, 1).tolist(), 'units, agreeing blocks', round(float(share), 2), flush=True)
        if not left < 3 or share < .15:
            raise SystemExit(info['image'] + ' does not line up with the drawing. Generate it again with the same framing, or fix its box and set "register": false.')
        b = [int(round(v)) for v in fit]
    im = np.asarray(im.resize((b[2] - b[0], b[3] - b[1]), Image.LANCZOS)).astype(float)
    if info.get('clear'):
        # Plain paper around the artwork is transparent.
        paper = nd.binary_opening(im[..., :3].min(-1) > info['clear'], iterations=2)
        lab, _ = nd.label(paper); sizes = np.bincount(lab.ravel()); edge = set(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]].tolist())
        # Paper ends at a drawn line. A highlight fades out.
        far, near = nd.distance_transform_edt(~paper, return_indices=True); rim = (far > 2 * k) & (far < 3.4 * k); own = lab[tuple(near)]
        tone = np.bincount(own[rim], im[..., :3].min(-1)[rim], len(sizes)) / np.maximum(np.bincount(own[rim], minlength=len(sizes)), 1)
        keep = [n for n in range(1, len(sizes)) if sizes[n] > 12 * k * k and tone[n] < 205 or n in edge and sizes[n] > 400 * k * k and tone[n] < 225]
        inside = nd.binary_dilation(np.isin(lab, keep), iterations=3) & (im[..., :3].min(-1) > info['clear'] - 14)
        lab = np.where(inside, 1, 0); keep = [1]
        im[..., 3] = nd.gaussian_filter(np.where(np.isin(lab, keep), 0., 255.), .7)
    if info.get('tone_from'):
        # Shift the plate to the colours the drawing uses in a named area, such as shaded hair behind the body.
        a = im[polygon(info['tone_from'], b, k) & (im[..., 3] > 250)][:, :3]; t = source[polygon(info['tone_to'], (0, 0, source.shape[1], source.shape[0]), k)][:, :3]
        im[..., :3] = np.clip((im[..., :3] - a.mean(0)) * np.clip(t.std() / a.std(), .5, 1) + t.mean(0), 0, 255)
    im = np.dstack([im, np.ones(im.shape[:2])])
    if info.get('except'):
        im[..., 4] = ~polygon(info['except'], b, k)
    return im, b


def plate_view(plates, names, box, crop):
    """Bring a plate into the crop and match its colours to the untouched artwork around it."""
    out = np.zeros(crop.shape); has = np.zeros(crop.shape[:2], bool)
    for name in names:
        im, b = plates[name]
        x0, y0, x1, y1 = max(box[0], b[0]), max(box[1], b[1]), min(box[2], b[2]), min(box[3], b[3])
        if x0 >= x1 or y0 >= y1:
            continue
        a = (slice(y0 - box[1], y1 - box[1]), slice(x0 - box[0], x1 - box[0])); part = im[y0 - b[1]:y1 - b[1], x0 - b[0]:x1 - b[0]]
        new = ~has[a] & (part[..., 4] > 0)
        out[a][new] = part[new][:, :4]; has[a] |= new
    gap = crop[..., :3] - out[..., :3]
    same = has & (np.abs(gap).max(-1) < 14) & (crop[..., 3] > 250) & (out[..., 3] > 250)
    w = nd.gaussian_filter(same.astype(float), 9)
    out[..., :3] += np.stack([nd.gaussian_filter(gap[..., c] * same, 9) for c in range(3)], -1) / np.maximum(w, .02)[..., None] * np.clip(w * 4, 0, 1)[..., None]
    out[..., :3] = np.clip(out[..., :3], 0, 255)
    return out, has


def over(layer, under):
    a = layer[..., 3:] / 255; b = under[..., 3:] / 255; t = a + b * (1 - a)
    return np.dstack([(layer[..., :3] * a + under[..., :3] * b * (1 - a)) / np.maximum(t, 1e-6), t * 255])


def grow(rgb, hole, known, skip=None, near=60, patch=7, seed=7):
    """Continue the surrounding artwork into the hole, coarse to fine, by matching patches."""
    skip = np.zeros(hole.shape, bool) if skip is None else skip & ~hole
    rng = np.random.default_rng(seed)
    levels = max(1, min(4, int(np.log2(max(8, nd.distance_transform_edt(hole).max() * 2) / 6)) + 1))
    cur = None
    for lv in range(levels - 1, -1, -1):
        z = 2 ** lv
        h, w = (hole.shape[0] + z - 1) // z, (hole.shape[1] + z - 1) // z
        pad = lambda a: np.pad(a, [(0, h * z - a.shape[0]), (0, w * z - a.shape[1])] + [(0, 0)] * (a.ndim - 2), mode='edge')
        K = pad((known & ~hole & ~skip).astype(float)).reshape(h, z, w, z).sum((1, 3))
        C = (pad(rgb * (known & ~hole & ~skip)[..., None])).reshape(h, z, w, z, 3).sum((1, 3)) / np.maximum(K, 1)[..., None]
        H = pad(hole).reshape(h, z, w, z).any((1, 3))
        good = (K > z * z * .6) & ~H
        void = pad(skip).reshape(h, z, w, z).any((1, 3)) & ~H
        i = nd.distance_transform_edt(~good, return_distances=False, return_indices=True)
        base = C[tuple(i)]
        if cur is None:
            img = np.stack([nd.gaussian_filter(base[..., c], 1.5) for c in range(3)], -1)
        else:
            img = np.stack([nd.zoom(cur[..., c], 2, order=1)[:h, :w] for c in range(3)], -1)
            img = np.pad(img, [(0, h - img.shape[0]), (0, w - img.shape[1]), (0, 0)], mode='edge')
        img[good] = C[good]
        img[void] = np.stack([nd.gaussian_filter(base[..., c], 2) for c in range(3)], -1)[void]
        r = patch // 2
        off = [(y, x) for y in range(-r, r + 1) for x in range(-r, r + 1)]
        ok = nd.binary_erosion(good, np.ones((patch, patch)))
        ok &= nd.distance_transform_edt(~H) < max(near / z, 2 * patch)
        src = np.argwhere(ok)
        dst = np.argwhere(nd.binary_dilation(H, np.ones((patch, patch))))
        dst = dst[(dst >= r).all(1) & (dst[:, 0] < h - r) & (dst[:, 1] < w - r)]
        if len(src) < 40 or not len(dst):
            cur = img; continue
        if len(src) > 25000:
            src = src[rng.choice(len(src), 25000, False)]
        take = lambda p: np.concatenate([img[p[:, 0] + y, p[:, 1] + x] for y, x in off], 1)
        S = take(src); mean = S.mean(0)
        _, _, V = np.linalg.svd((S - mean)[rng.choice(len(S), min(4000, len(S)), False)], full_matrices=False)
        V = V[:14].T
        place = 9. * z / max(1, patch)
        tree = cKDTree(np.c_[(S - mean) @ V, src * place])
        trust = np.exp(-nd.distance_transform_edt(H) / 3.)
        for _ in range(7 if lv else 4):
            dist, j = tree.query(np.c_[(take(dst) - mean) @ V, dst * place], eps=.6, workers=8)
            weight = np.exp(-(dist / (np.percentile(dist, 70) + 1e-6)) ** 2) * trust[dst[:, 0], dst[:, 1]] + 1e-6
            add = np.zeros_like(img); tot = np.zeros(img.shape[:2])
            for y, x in off:
                p, q = dst + [y, x], src[j] + [y, x]
                np.add.at(add, (p[:, 0], p[:, 1]), img[q[:, 0], q[:, 1]] * weight[:, None])
                np.add.at(tot, (p[:, 0], p[:, 1]), weight)
            use = H & (tot > 0)
            img[use] = (add[use] / tot[use][:, None])
        cur = img
    return cur[:hole.shape[0], :hole.shape[1]]


def small_grow(crop, hole, known, deep, z):
    """Paint at drawing resolution, then scale back up."""
    h, w = crop.shape[:2]; sy, sx = (h + z - 1) // z, (w + z - 1) // z
    P = lambda a: np.pad(a, [(0, sy * z - h), (0, sx * z - w)] + [(0, 0)] * (a.ndim - 2), mode='edge')
    rgb = P(crop[..., :3]).reshape(sy, z, sx, z, 3).mean((1, 3))
    block = lambda a, f: getattr(P(a).reshape(sy, z, sx, z), f)((1, 3))
    small = block(hole, 'any')
    if small.any():
        rgb = grow(rgb, small, block(known, 'all'), None if deep is None else block(deep, 'any'))
    big = np.stack([nd.zoom(rgb[..., c], z, order=1, grid_mode=True, mode='nearest') for c in range(3)], -1)[:h, :w]
    if deep is None:
        blend = np.clip(nd.gaussian_filter(hole.astype(float), .6) * 2, 0, 1)[..., None]
        return crop[..., :3] * (1 - blend) + big * blend
    return big


def strokes(rgb, lines, box, k, allowed):
    """Redraw outlines that pass behind a removed part."""
    x0, y0, x1, y1 = box; q = 4
    for l in lines:
        im = Image.new('L', ((x1 - x0) * q, (y1 - y0) * q))
        p = np.array(l['points'], float)
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        from scipy.interpolate import PchipInterpolator
        u = np.linspace(0, t[-1], max(2, int(t[-1] * k)))
        c = np.c_[[PchipInterpolator(t, p[:, i])(u) for i in (0, 1)]].T
        r = l.get('width', 2) * k * q / 2
        d = ImageDraw.Draw(im)
        for x, y in c:
            X, Y = (x * k - x0) * q, (y * k - y0) * q
            d.ellipse((X - r, Y - r, X + r, Y + r), fill=255)
        a = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255. * allowed
        rgb = rgb * (1 - a[..., None]) + np.array(l.get('color', [34, 18, 44])) * a[..., None]
    return rgb


def straight_share(alpha, inside, tone):
    """Share of the cut border that runs straight through artwork. A straight line in the drawing is no fault."""
    m = np.pad(alpha > 127, 2)
    art = np.pad(inside, 2)
    tone = np.pad(tone, 2, mode='edge')
    total = flat = 0
    for axis in (0, 1):
        before, after = m & ~np.roll(m, 1, axis), m & ~np.roll(m, -1, axis)
        # Two pixels just inside against two just outside: a drawn edge shows as a step.
        at = lambda k: np.roll(tone, -k, axis)
        step = np.where(before, np.abs(at(0) + at(1) - at(-1) - at(-2)), np.abs(at(0) + at(-1) - at(1) - at(2))) / 2
        e = before | after
        rows = np.moveaxis(e & nd.binary_erosion(art, iterations=2), axis, 0)
        lab, n = nd.label(rows, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])
        if n:
            size = np.bincount(lab.ravel())
            drawn = nd.median(np.moveaxis(step, axis, 0), lab, np.arange(n + 1)) > 10
            size[0] = 0
            flat += size[(size >= 24) & ~drawn].sum()
        total += (e & art).sum()
    return float(flat / max(1, total))


def left_below(piece, below):
    """Share of a part's drawn lines that the picture still shows once the part is lifted off.

    At rest a copy underneath is hidden exactly, so no comparison with the drawing finds it.
    It shows as a second line as soon as the part swings.
    """
    slope = lambda a: np.hypot(nd.sobel(luma(a), 0), nd.sobel(luma(a), 1)) / 8
    top, low = slope(piece), slope(below)
    line = nd.binary_erosion(piece[..., 3] > 250, iterations=2) & (top > 10)
    same = line & (np.abs(piece[..., :3] - below[..., :3]).max(-1) < 16) & (np.abs(top - low) < .4 * top)
    return float(same.sum() / max(1, line.sum()))


def cut(plan_path, output):
    plan_path = Path(plan_path); plan = json.loads(plan_path.read_text(encoding='utf-8-sig'))
    out = Path(output)
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Output folder must be new or empty.')
    out.mkdir(parents=True, exist_ok=True)
    img = np.asarray(Image.open(plan_path.parent / plan['image']).convert('RGBA')).astype(float)
    H, W = img.shape[:2]; k = float(plan.get('scale', 1)); z = max(1, int(round(k)))
    original = img.copy(); stack = []; report = []
    plates = {n: load_plate(v, plan_path.parent, k, img) for n, v in plan.get('plates', {}).items()}
    todo = list(plan['parts'])
    while todo:
        # Parts of one group lie on the same surface. They are lifted together and painted over once.
        batch = [todo.pop(0)]
        while todo and batch[0].get('group') and todo[0].get('group') == batch[0]['group']:
            batch.append(todo.pop(0))
        jobs = []
        for part in batch:
            shapes = part['shape'] if isinstance(part['shape'][0][0], list) else [part['shape']]
            pts = np.concatenate([np.array(q, float) for q in shapes]) * k
            jobs.append((part, shapes, pts))
        reach = max(part.get('reveal', 14) for part in batch) * k
        pad = int(max(12 * k, reach) + 70 * min(k, 2.5)); pts = np.concatenate([j[2] for j in jobs])
        box = (max(0, int(pts[:, 0].min()) - pad), max(0, int(pts[:, 1].min()) - pad), min(W, int(pts[:, 0].max()) + pad), min(H, int(pts[:, 1].max()) + pad))
        view = (slice(box[1], box[3]), slice(box[0], box[2])); crop = img[view].copy(); shape = crop.shape[:2]
        wide = np.zeros(shape, bool); hole = wide.copy(); held = wide.copy(); behind = crop[..., 3] > 200; masks = []; lines = []
        names = [n for part in batch for n in part.get('plate', [])]; names = list(dict.fromkeys(names))
        plate, has = plate_view(plates, names, box, crop) if names else (None, np.zeros(shape, bool))
        diff = nd.gaussian_filter(np.where(has, np.abs(over(crop, np.full(crop.shape, 255.)) - over(plate, np.full(crop.shape, 255.)))[..., :3].max(-1), 0), .8) if names else None
        for part, shapes, _ in jobs:
            if part.get('repaint'):
                # Extend this part under whatever covered it, using only its own colours.
                area = polygon(part['repaint'], box, k)
                crop[..., :3] = small_grow(crop, area, polygon(part['repaint_from'], box, k) & ~area, None, z)
                crop[..., 3] = np.where(area, 255, crop[..., 3])
            if part.get('ink'):
                crop[..., :3] = strokes(crop[..., :3], part['ink'], box, k, 1.)
        for part, shapes, pts in jobs:
            snap = part.get('snap', 4) * k; line = part.get('line', 2) * k; near = int(snap + line + 6 * k)
            sub = (slice(max(0, int(pts[:, 1].min()) - box[1] - near), int(pts[:, 1].max()) - box[1] + near), slice(max(0, int(pts[:, 0].min()) - box[0] - near), int(pts[:, 0].max()) - box[0] + near))
            rough = polygon(shapes, box, k); mask = np.zeros(shape, bool)
            if part.get('by') == 'difference':
                # Whatever the plate no longer shows is the part.
                hit = nd.binary_closing(diff > part.get('level', 12), iterations=int(round(.6 * k))) & rough & (crop[..., 3] > 40)
                if part.get('unlike'):
                    # Keep the colours of this part, for example cool hair in front of warm skin.
                    tint = lambda a: np.stack([a[..., 0] - a[..., 1], a[..., 1] - a[..., 2]], -1)
                    close = lambda c: np.min([((tint(crop) - tint(np.array(q, float))) ** 2).sum(-1) for q in c], 0)
                    own = nd.median_filter((close(part['like']) <= close(part['unlike'])).astype('u1'), 5).astype(bool)
                    hit = nd.binary_fill_holes(nd.binary_closing(hit & own, iterations=int(k))) & rough & own
                lab, n = nd.label(hit, np.ones((3, 3))); size = np.bincount(lab.ravel()); size[0] = 0
                mask = np.isin(lab, np.nonzero(size > (3 * k) ** 2)[0])
            else:
                mask[sub] = snap_mask(crop[sub], rough[sub], snap, line) if snap else (rough & (crop[..., 3] > 40))[sub]
            opened = polygon(part['open'], box, k) if part.get('open') else np.zeros(shape, bool)
            mask = np.where(opened, rough & (crop[..., 3] > 40), mask)
            if part.get('fill'):
                mask |= polygon(part['fill'], box, k) & (crop[..., 3] > 40)
            if part.get('holes'):
                mask &= ~polygon(part['holes'], box, k)
            ring = nd.binary_dilation(mask, iterations=max(2, int(round(part.get('halo', .9) * k))))
            if part.get('shadow_shift'):
                dx, dy = (np.array(part['shadow_shift']) * k).round().astype(int)
                far = nd.shift(mask.astype('u1'), (dy, dx), order=0).astype(bool) | nd.shift(mask.astype('u1'), (dy // 2, dx // 2), order=0).astype(bool)
                ring |= nd.binary_dilation(far, iterations=int(1.5 * k))
            if part.get('shadow'):
                ring |= polygon(part['shadow'], box, k)
            if names and part.get('cast', 12):
                # Its cast shadow is what else changed close to it.
                ring |= nd.binary_opening(diff > 7, iterations=1) & (nd.distance_transform_edt(~mask) < part.get('cast', 12) * k) & has
            if part.get('by') == 'difference':
                ring &= nd.binary_dilation(rough, iterations=int(2 * k))
            keep = ring
            if part.get('clean'):
                # Old shading around the part would stay behind when it moves. Take the whole area from the plate.
                ring = ring | rough & has; keep = nd.binary_dilation(mask, iterations=int(round(1.6 * k)))
            wide |= ring; held |= opened
            hole |= ring & ((nd.distance_transform_edt(mask) <= part.get('reveal', 14) * k) | ~mask)
            if part.get('source'):
                behind &= polygon(part['source'], box, k)
            if part.get('avoid'):
                behind &= ~polygon(part['avoid'], box, k)
            lines += part.get('lines', []); masks.append((part, mask, opened, keep))
        hole &= ~held
        deep = wide & ~hole & ~held; gone = hole | deep
        rest = hole & ~has
        big = small_grow(crop, rest, behind & ~gone, deep & ~has, z) if (gone & ~has).any() else crop[..., :3].copy()
        if names:
            big = np.where(has[..., None], plate[..., :3], big)
        blend = nd.gaussian_filter(gone.astype(float), .6) * nd.binary_dilation(gone)
        rgb = crop[..., :3] * (1 - blend[..., None]) + big * blend[..., None]
        if lines:
            rgb = strokes(rgb, lines, box, k, nd.gaussian_filter(nd.binary_dilation(gone, iterations=2).astype(float), .8))
        alpha = crop[..., 3].copy()
        if names:
            alpha = crop[..., 3] * (1 - blend) + np.where(has, plate[..., 3], crop[..., 3]) * blend
        elif not batch[0].get('solid', True):
            # Transparent surroundings stay transparent when nothing is behind the part.
            empty = nd.distance_transform_edt(~((crop[..., 3] < 40) & ~wide)); art = nd.distance_transform_edt(~(behind & ~gone))
            alpha = np.where(gone & (empty < art), 0, alpha)
            alpha = np.where(gone, nd.gaussian_filter(alpha, .8), alpha)
        img[view] = np.dstack([rgb, alpha])
        # Every erased pixel belongs to the closest part of the group.
        away = np.stack([nd.distance_transform_edt(~m[1]) for m in masks]); owner = away.argmin(0)
        now = img[view].copy(); layers = []
        for n in range(len(masks) - 1, -1, -1):
            part, mask, opened, ring = masks[n]; layer = matte(mask, crop, now)
            if part.get('open'):
                layer = np.where(opened[..., None], np.dstack([crop[..., :3], crop[..., 3] * mask]), layer)
            layer = settle(layer, now, crop, nd.binary_dilation(ring, iterations=2) & (owner == n) & ~held, mask, 1.6 * k)
            if part.get('by') == 'difference':
                layer[..., 3] *= nd.binary_dilation(mask | ring, iterations=2)
            # Loose crumbs next to a part are remains of other lines, not part of it.
            lab, count = nd.label(layer[..., 3] > 6, np.ones((3, 3)))
            if count > 1:
                size = np.bincount(lab.ravel()); own = np.bincount(lab[mask], minlength=count + 1) > 0
                layer[..., 3] *= (own | (size > (5 * k) ** 2))[lab] | (lab == 0)
            now = over(layer, now); layers.append((part['name'], layer))
        for name, layer in reversed(layers):
            ys, xs = np.nonzero(layer[..., 3] >= 1)
            if not len(ys):
                raise SystemExit(name + ': nothing was selected.')
            piece = np.clip(np.round(layer[ys.min():ys.max() + 1, xs.min():xs.max() + 1]), 0, 255).astype('u1')
            Image.fromarray(piece).save(out / (name + '.png'))
            stack.append((name, box[0] + int(xs.min()), box[1] + int(ys.min()), piece))
            report.append(dict(name=name, x=stack[-1][1], y=stack[-1][2], width=piece.shape[1], height=piece.shape[0], straight_border=round(straight_share(piece[..., 3], np.ones(piece.shape[:2], bool), luma(original[stack[-1][2]:stack[-1][2] + piece.shape[0], stack[-1][1]:stack[-1][1] + piece.shape[1]])), 3)))
            print(name, piece.shape[1], piece.shape[0], 'straight', report[-1]['straight_border'], flush=True)
    base = np.clip(np.round(img), 0, 255).astype('u1'); Image.fromarray(base).save(out / (plan.get('base', 'Base') + '.png'))
    # Put everything back. The rest pose has to match the source.
    back = Image.fromarray(base)
    for entry, (name, x, y, piece) in zip(reversed(report), reversed(stack)):
        under = Image.new('RGBA', piece.shape[1::-1], (128, 128, 128, 255)); under.alpha_composite(back.crop((x, y, x + piece.shape[1], y + piece.shape[0])))
        entry['left_below'] = round(left_below(piece.astype(float), np.asarray(under).astype(float)), 3)
        t = Image.new('RGBA', back.size); t.paste(Image.fromarray(piece), (x, y)); back.alpha_composite(t)
    a, b = np.asarray(back).astype(float), original
    err = np.abs(a[..., :3] * a[..., 3:] / 255 - b[..., :3] * b[..., 3:] / 255).max(-1)
    summary = dict(parts=report, rebuilt_mean_error=round(float(err.mean()), 3), rebuilt_over_24=int((err > 24).sum()), pixels=int((b[..., 3] > 0).sum()))
    back.save(out / 'rebuilt.png')
    (out / 'cutout.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
    copies = [f"{p['name']} {p['left_below']:.0%}" for p in report if p['left_below'] > .1]
    if copies:
        print('still drawn below themselves, open the layers underneath:', ', '.join(copies))
    print('rebuilt mean error', summary['rebuilt_mean_error'], 'pixels over 24:', summary['rebuilt_over_24'])
    return summary


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    cut(sys.argv[1], sys.argv[2])
