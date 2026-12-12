# endswap.py in.mp4 out.mp4 : replace the v1 end card (end-overlay-dark-bg.png) with v2 (end916_overlay.png) in a finished Reel.
# Fade weight k per frame is measured on the follow-icon row (same in v1/v2). Band y 1330..1540 only: un-blend v1
# (V = B(1-ak) + C ak), fill pixels where v1 hid the background from neighbours, blend v2. Frames before the
# re-encode keyframe stay bit-identical (stream copy); audio copied.
import sys, os, subprocess, numpy as np, tempfile, shutil
from PIL import Image
inp, out = sys.argv[1:3]; W, H = 1080, 1920; Y0, Y1 = 1330, 1540
def L(p): a = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255; return a[..., :3], a[..., 3:4]
C1, A1 = L(os.environ.get('V1', '/home/user/w/endv2/v1.png')); C2, A2 = L(os.environ.get('V2', '/home/user/w/endv2/v2.png'))
m = A1[..., 0] > 0.99; m[1330:] = False; ys, xs = np.nonzero(m)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', inp]))
# pass 1: d per frame over the last 6 s
st = max(0, dur - 6)
def frames(src, ss=0):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
FS = W * H * 3 // 2
def yframes(src, ss=0):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', src, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(FS)
        if len(b) < FS: return
        yield bytearray(b)
def y2r(Y, U, V):   # BT.601 limited, as ffmpeg's default; U, V full-res
    y = (Y - 16) * 1.164383; u = U - 128; v = V - 128
    return np.clip(np.stack([y + 1.596027 * v, y - 0.391762 * u - 0.812968 * v, y + 2.017232 * u], -1) / 255, 0, 1)
def r2y(rgb):
    r, g, b = [rgb[..., i] * 255 for i in range(3)]
    Y = 16 + 0.256788 * r + 0.504129 * g + 0.097906 * b; U = 128 - 0.148223 * r - 0.290993 * g + 0.439216 * b; V = 128 + 0.439216 * r - 0.367788 * g - 0.071427 * b
    return Y, U, V
def band_rgb(buf):
    a = np.frombuffer(buf, np.uint8); Y = a[:W * H].reshape(H, W)[Y0:Y1].astype(np.float32)
    U = a[W * H:W * H * 5 // 4].reshape(H // 2, W // 2)[Y0 // 2:Y1 // 2].astype(np.float32).repeat(2, 0).repeat(2, 1)
    V = a[W * H * 5 // 4:].reshape(H // 2, W // 2)[Y0 // 2:Y1 // 2].astype(np.float32).repeat(2, 0).repeat(2, 1)
    return y2r(Y, U, V)
def put_band(buf, rgb):
    Yn, Un, Vn = r2y(rgb); a = np.frombuffer(buf, np.uint8).copy()
    a[:W * H].reshape(H, W)[Y0:Y1] = np.clip(Yn + .5, 0, 255).astype(np.uint8)
    q = lambda c: np.clip(c.reshape((Y1 - Y0) // 2, 2, W // 2, 2).mean((1, 3)) + .5, 0, 255).astype(np.uint8)
    a[W * H:W * H * 5 // 4].reshape(H // 2, W // 2)[Y0 // 2:Y1 // 2] = q(Un)
    a[W * H * 5 // 4:].reshape(H // 2, W // 2)[Y0 // 2:Y1 // 2] = q(Vn)
    return a.tobytes()
def lum(buf): return (np.frombuffer(buf, np.uint8)[:W * H].reshape(H, W).astype(np.float32) - 16) / 219
d = np.array([np.abs(f[ys, xs].astype(np.float32) / 255 - C1[ys, xs]).mean() for f in frames(inp, st)])
dp = d[-1]
if not os.environ.get('FADE') and dp > float(os.environ.get('THR', '0.06')): sys.exit(f'NO v1 end card found (plateau d={dp:.3f})')
j1 = len(d) - 1
while j1 > 0 and d[j1 - 1] < dp + 0.012: j1 -= 1          # first frame of the settled card (noise-tolerant)
j0 = j1
while j0 > 0 and d[j0 - 1] > d[j0] + 0.003: j0 -= 1       # start of the drop
dref = d[j0 - 1] if j0 > 0 else d[0]
k = np.zeros(len(d)); k[j0:] = np.clip(1 - (d[j0:] - dp) / (dref - dp), 0, 1); k[j1:] = 1
if os.environ.get('FADE'):     # manual fade 'start,len' for footage where the measure is noisy
    fs_, fl_ = map(float, os.environ['FADE'].split(',')); j0 = round((fs_ - st) * 30); j1 = j0 + round(fl_ * 30)
    k = np.zeros(len(d)); k[j0:j1] = np.linspace(1 / (j1 - j0), 1, j1 - j0); k[j1:] = 1
t0 = st + j0 / 30
if not 0.6 <= (j1 - j0) / 30 <= 1.0: sys.exit(f'odd fade length {(j1-j0)/30:.2f}s, check by hand')
kf = [float(x.strip(b',')) for x in subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-skip_frame', 'nokey', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', inp]).split()]
K = max([x for x in kf if x <= t0 - 0.1] or [0.0]); NK = round(K * 30)
print(f'fade {t0:.3f}s over {(j1-j0)/30:.2f}s (dref {dref:.3f} plateau {dp:.3f}); keyframe {K:.3f}')
def fill(B, known):
    B = B.copy(); mm = known.astype(np.float32)
    for _ in range(80):
        if mm.min() > 0: break
        s = np.zeros_like(B); c = np.zeros_like(mm)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            s += np.roll(B * mm, (dy, dx), (0, 1)); c += np.roll(mm, (dy, dx), (0, 1))
        new = (mm[..., 0] == 0) & (c[..., 0] > 0); B[new] = s[new] / c[new]; mm[new] = 1
    return B
near = A1[Y0:Y1, :, 0] > 0.02
for _ in range(4): near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
c1, a1, c2, a2 = C1[Y0:Y1], A1[Y0:Y1], C2[Y0:Y1], A2[Y0:Y1]
D = tempfile.mkdtemp(); tail = D + '/t.mp4'
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '14'), '-maxrate', '20M', '-bufsize', '40M', '-profile:v', 'high', '-an', tail], stdin=subprocess.PIPE)
n = 0; Bref = None; PAD = 90; prev = None
def shifted(Bx, dy):        # Bx rows moved down by dy (fractional), cropped to the band
    i = int(np.floor(dy)); fr = dy - i; a = Bx[PAD - i:PAD - i + (Y1 - Y0)]; b = Bx[PAD - i - 1:PAD - i - 1 + (Y1 - Y0)]
    return a * (1 - fr) + b * fr
GY, GX = np.mgrid[200:1300:3, 80:1000:3]; GM = A1[GY, GX, 0] == 0; GY, GX = GY[GM], GX[GM]
def glob_dy(R, F, lo, hi, step):   # vertical drift of the background, fitted on the card's transparent area (rows 200..1300)
    v = F[GY, GX]; out = []
    for dy in np.arange(lo, hi + 1e-6, step):
        y = GY - dy; i = np.floor(y).astype(int); fr = y - i
        src = R[i, GX] * (1 - fr) + R[i + 1, GX] * fr; g = v.mean() / src.mean(); out.append((np.abs(src * g - v).mean(), dy))
    return min(out)
def best_dy(Bx, B, kn, lo, hi, step):
    sub = kn.copy(); sub[:, ::2] = False; sub[::2] = False
    errs = [(np.abs(shifted(Bx, dy)[sub] - B[sub]).mean(), dy) for dy in np.arange(lo, hi + 1e-6, step)]
    return min(errs)
for i, buf in enumerate(yframes(inp, K)):
    t = K + i / 30; j = round((t - st) * 30); kk = k[j] if 0 <= j < len(k) else (1.0 if t > st else 0.0)
    if kk == 0:   # last frame before the card: background reference
        a_ = np.frombuffer(buf, np.uint8); Yf = a_[:W * H].reshape(H, W).astype(np.float32)
        Uf = a_[W * H:W * H * 5 // 4].reshape(H // 2, W // 2).astype(np.float32).repeat(2, 0).repeat(2, 1)
        Vf = a_[W * H * 5 // 4:].reshape(H // 2, W // 2).astype(np.float32).repeat(2, 0).repeat(2, 1)
        Bref = y2r(Yf, Uf, Vf)[Y0 - PAD:Y1 + PAD]; Rful = lum(buf); prev = None
    if kk > 0:
        V = band_rgb(buf); ao, an = a1 * kk, a2 * kk
        known = ((1 - ao) > 0.2) & ~near[..., None]
        B = np.where(known, (V - c1 * ao) / np.maximum(1 - ao, 1e-3), 0)
        kn = known[..., 0]; B = np.clip(B, 0, 1)
        if Bref is not None and not os.environ.get('FILL'):
            Fl = lum(buf)
            if os.environ.get('NODRIFT'): prev = 0.0
            if os.environ.get('NODRIFT'): e, dy = 0.0, 0.0      # moving footage (nature): no pattern drift, use the pre-card frame as is
            else:
                e, dy = glob_dy(Rful, Fl, -80, 80, 1) if prev is None else glob_dy(Rful, Fl, prev - 3, prev + 3, 1)
                e, dy = glob_dy(Rful, Fl, dy - 1, dy + 1, 0.125)
            dy = float(np.clip(dy, -(PAD - 2), PAD - 2)); prev = dy; S = shifted(Bref, dy)
            g = B[kn].mean(0) / np.maximum(S[kn].mean(0), 1e-3); B = np.where(known, B, np.clip(S * g, 0, 1))
            if i % 15 == 0: print(f'  t {t:.2f} k {kk:.2f} dy {dy:+.2f} err {e:.4f}')
        elif os.environ.get('FILL') == '2':      # normalized-convolution inpaint: smooth, no blocks (moving footage)
            from scipy import ndimage as _nd
            mm = known[..., 0].astype(np.float32); num = np.stack([_nd.gaussian_filter(B[..., c] * mm, 7) for c in range(3)], -1)
            den = _nd.gaussian_filter(mm, 7)[..., None]; B = np.where(known, B, num / np.maximum(den, 1e-4))
        else: B = fill(B, known.repeat(3, 2))
        buf = put_band(buf, np.clip(B * (1 - an) + c2 * an, 0, 1))
    enc.stdin.write(bytes(buf)); n += 1
enc.stdin.close(); enc.wait()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-frames:v', str(NK), '-an', '-c', 'copy', D + '/h.mp4'], check=True)
open(D + '/l.txt', 'w').write(f"file '{D}/h.mp4'\nfile '{tail}'\n") if K > 0 else open(D + '/l.txt', 'w').write(f"file '{tail}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', D + '/l.txt', '-i', inp, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', out], check=True)
cnt = lambda p: int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p]))
print('frames in', cnt(inp), 'out', cnt(out)); shutil.rmtree(D)
