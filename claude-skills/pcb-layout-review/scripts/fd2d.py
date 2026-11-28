"""2D finite-difference quasi-static solver for PCB trace cross-sections (Z0, eps_eff).
Stack (bottom->top) for JLC04121H-3313: BOT Cu 0.035 | PP 0.0994 er4.10 | IN2 Cu 0.0152 | core 0.865 er4.55 |
IN1 Cu 0.0152 | PP 0.0994 er4.10 | TOP Cu 0.0406 | (optional soldermask 0.02 er3.8) | air.
Usage: python fd2d.py  -> runs calibration + RF sweeps."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, sys, json

C0 = 299792458.0
def solve(w, gap_top, slot1, slot2, bot_ground=True, mask=True, dx=0.01, half=3.0, air=1.5,
          stack=None, ref_only_in1=False):
    """w, gap_top, slot half-widths in mm. slot=None -> no cut (solid plane). Returns Z0, eps_eff."""
    if stack is None:
        stack = [('BOT', 0.035, 'cu'), ('PP2', 0.0994, 4.10), ('IN2', 0.0152, 'cu'), ('CORE', 0.865, 4.55),
                 ('IN1', 0.0152, 'cu'), ('PP1', 0.0994, 4.10), ('TOP', 0.0406, 'cu')]
    ys = []; y = 0.0
    for name, t, m in stack: ys.append((name, y, y + t, m)); y += t
    top_y = y
    H = top_y + air
    nx = int(round(2 * half / dx)) + 1; ny = int(round(H / dx)) + 1
    X = np.linspace(-half, half, nx); Y = np.linspace(0, H, ny)
    XX, YY = np.meshgrid(X, Y, indexing='xy')
    def run(dielectric):
        eps = np.ones((ny, nx))
        fixed = np.zeros((ny, nx), bool); val = np.zeros((ny, nx))
        for name, y0, y1, m in ys:
            inl = (YY >= y0 - 1e-9) & (YY <= y1 + 1e-9)
            if m == 'cu':
                if name == 'TOP':
                    sig = inl & (np.abs(XX) <= w / 2 + 1e-9)
                    gnd = inl & (np.abs(XX) >= w / 2 + gap_top - 1e-9) if gap_top is not None else np.zeros_like(inl)
                    fixed |= sig | gnd; val[sig] = 1.0
                else:
                    slot = {'IN1': slot1, 'IN2': slot2, 'BOT': None if bot_ground else 99}[name]
                    gnd = inl & (np.abs(XX) >= slot - 1e-9) if slot is not None else inl
                    fixed |= gnd
                    # copper layer gaps are dielectric of neighbour (prepreg)
                    if dielectric: eps[inl & ~gnd] = 4.1
            else:
                if dielectric: eps[inl] = m
        if mask and dielectric:
            mk = (YY > top_y) & (YY <= top_y + 0.02 + 1e-9)
            eps[mk] = 3.8
            # mask also fills top-layer gaps
            tl = (YY >= ys[-1][1] - 1e-9) & (YY <= top_y + 1e-9) & ~fixed
            eps[tl] = 3.8
        # boundary: bottom is the BOT copper (grounded); top and sides are open (Neumann: no neighbour term)
        fixed[0, :] = True
        idx = -np.ones((ny, nx), int); free = ~fixed; idx[free] = np.arange(free.sum())
        N = free.sum(); rows = []; cols = []; data = []; b = np.zeros(N)
        def face(e1, e2): return 0.5 * (e1 + e2)
        jj0, ii0 = np.nonzero(free)
        diag = np.zeros(N)
        for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ok = (jj0 + dj >= 0) & (jj0 + dj < ny) & (ii0 + di >= 0) & (ii0 + di < nx)
            jj, ii = jj0[ok], ii0[ok]
            j2, i2 = jj + dj, ii + di
            # face next to a conductor/boundary takes the free node's permittivity
            f = np.where(free[j2, i2], face(eps[jj, ii], eps[j2, i2]), eps[jj, ii])
            k = idx[jj, ii]
            diag += np.bincount(k, weights=f, minlength=N)
            nb_free = free[j2, i2]
            rows.append(k[nb_free]); cols.append(idx[j2, i2][nb_free]); data.append(-f[nb_free])
            b += np.bincount(k[~nb_free], weights=f[~nb_free] * val[j2, i2][~nb_free], minlength=N)
        rows.append(np.arange(N)); cols.append(np.arange(N)); data.append(diag)
        A = sp.csr_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))
        phi = val.copy(); phi[free] = spl.spsolve(A, b)
        # energy: sum over horizontal and vertical edges
        e0 = 8.854e-12
        def fe(a, b, fa, fb):
            return np.where(fa & fb, 0.5 * (a + b), np.where(fa, a, b))
        ex = (phi[:, 1:] - phi[:, :-1]) / (dx * 1e-3); exf = fe(eps[:, 1:], eps[:, :-1], free[:, 1:], free[:, :-1])
        ey = (phi[1:, :] - phi[:-1, :]) / (dx * 1e-3); eyf = fe(eps[1:, :], eps[:-1, :], free[1:, :], free[:-1, :])
        W = 0.5 * e0 * ((exf * ex ** 2).sum() + (eyf * ey ** 2).sum()) * (dx * 1e-3) ** 2
        return 2 * W  # C per meter for V=1
    C = run(True); Ca = run(False)
    Z = 1 / (C0 * np.sqrt(C * Ca)); ee = C / Ca
    return Z, ee

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode in ('cal', 'all'):
        # calibration: plain microstrip w=0.1524mm over solid IN1 (h=0.0994), no top ground, no mask
        z, e = solve(0.1524, None, None, None, mask=False, dx=0.005, half=1.5, air=1.0)
        print(f'CAL microstrip w=6mil over IN1, no mask: Z={z:.1f} ohm eeff={e:.2f}  (Hammerstad ~49.8 with t=1.38; ~49 with t=1.6)')
    if mode in ('rf', 'all'):
        print('Current RF geometry: w=0.61, top gap 0.267, IN1/IN2 slot half 0.60 (slot 1.2mm wide), BOT solid')
        for m in (False, True):
            z, e = solve(0.61, 0.267, 0.60, 0.60, mask=m)
            print(f'  mask={m}: Z={z:.1f} ohm eeff={e:.2f}')
        print('w=0.54, keep top copper edge where it is (gap 0.302), slots 0.60:')
        for m in (False, True):
            z, e = solve(0.54, 0.302, 0.60, 0.60, mask=m); print(f'  mask={m}: Z={z:.1f} eeff={e:.2f}')
        print('w=0.54, slots 0.60, sweep top gap (with soldermask):')
        for gtop in (0.10, 0.15, 0.20, 0.25, 0.30, 0.35):
            z, e = solve(0.54, gtop, 0.60, 0.60, mask=True); print(f'  gap {gtop:.2f} mm: Z={z:.1f}')
        print('w=0.54, top gap 0.20, sweep IN1/IN2 slot half-width (with soldermask):')
        for s in (0.45, 0.55, 0.65, 0.75, 0.90, 1.10):
            z, e = solve(0.54, 0.20, s, s, mask=True); print(f'  slot half {s:.2f} (slot {2*s:.2f} mm): Z={z:.1f}')
