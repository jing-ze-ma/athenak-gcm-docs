"""Flowcharts of the line-RV pipeline page (source/line_rv_pipeline.rst).

    python tools/line_rv_flowcharts.py OUTDIR [PNGDIR]

Writes OUTDIR/{overview,geometry,raytrace,ccf_rv,two_rv}.svg (and PNG copies into PNGDIR for checking).
All text is converted to paths, so the fonts look the same in every browser.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch  # noqa: E402

plt.rcParams.update({'font.family': 'DejaVu Sans', 'mathtext.fontset': 'dejavusans',
                     'svg.fonttype': 'path', 'font.size': 10})
OUT = sys.argv[1]
PNG = sys.argv[2] if len(sys.argv) > 2 else None
FS, FT = 9.5, 10.5                       # body / title font size [pt]
LH = FS*1.45/72                          # line height [in]
STY = {'data': ('#e8f0fb', '#2b5c9e'), 'input': ('#fdf3e1', '#b07a1a'),
       'out': ('#e6f4ea', '#2e7d32'), 'op': ('#f4f4f4', '#666666'), 'warn': ('#fdecea', '#b23b3b')}
MONO = 'DejaVu Sans Mono'


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect('equal')
    ax.axis('off')
    return fig, ax


def bh(lines, title=True):
    return 0.22 + LH*(len(lines) + (1.1 if title else 0))


def box(ax, x, ytop, w, title, lines=(), kind='data', mono_first=False, h=None):
    """box centred at x, top edge at ytop; returns (x, ytop, w, h)."""
    h = h or bh(lines, bool(title))
    fc, ec = STY[kind]
    ax.add_patch(FancyBboxPatch((x - w/2, ytop - h), w, h, boxstyle='round,pad=0,rounding_size=0.1',
                                fc=fc, ec=ec, lw=1.3))
    y = ytop - 0.11 - LH*0.55
    if title:
        ax.text(x, y, title, ha='center', va='center', fontsize=FT, weight='bold', color='#1a1a1a')
        y -= LH*1.1
    for i, ln in enumerate(lines):
        ax.text(x, y, ln, ha='center', va='center', fontsize=FS, color='#222222',
                family=MONO if (mono_first and i == 0) else None)
        y -= LH
    return (x, ytop, w, h)


def arrow(ax, p0, p1, color='#333333', ls='-', lw=1.4, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=13, color=color, lw=lw,
                                 linestyle=ls, connectionstyle='arc3,rad=%g' % rad, shrinkA=0, shrinkB=0))


def oplabel(ax, x, y, lines, ha='left'):
    """operation label: first line = script.function (monospace, dark red), rest plain."""
    n = len(lines)
    y0 = y + LH*(n - 1)/2
    for i, ln in enumerate(lines):
        ax.text(x, y0 - i*LH, ln, ha=ha, va='center', fontsize=FS,
                family=MONO if i == 0 else None, color='#8b1a1a' if i == 0 else '#333333')


def bottom(b):
    return b[1] - b[3]


def legend(ax, x, y):
    for k, (lab, kind) in enumerate((('data product', 'data'), ('external input', 'input'),
                                     ('result', 'out'))):
        fc, ec = STY[kind]
        ax.add_patch(FancyBboxPatch((x + k*2.0, y - 0.11), 0.32, 0.22,
                                    boxstyle='round,pad=0,rounding_size=0.05', fc=fc, ec=ec, lw=1.2))
        ax.text(x + k*2.0 + 0.42, y, lab, va='center', fontsize=FS)
    ax.text(x + 6.1, y, 'script.function', va='center', fontsize=FS, family=MONO, color='#8b1a1a')
    ax.text(x + 7.85, y, '= operation', va='center', fontsize=FS)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.svg'), bbox_inches='tight', pad_inches=0.08)
    if PNG:
        fig.savefig(os.path.join(PNG, name + '.png'), dpi=110, bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


# ------------------------------------------------------------------------------------- 1. overview
def overview():
    W, H = 11.0, 13.8
    fig, ax = canvas(W, H)
    legend(ax, 0.3, H - 0.3)
    XM, WM = 5.0, 5.0                  # main column
    XL, WL = 1.25, 2.3                 # inputs (left)
    XR, WR = 9.35, 3.0                 # vcal branch (right)
    G = 0.95                           # gap between main boxes
    y = H - 0.7
    b1 = box(ax, XM, y, WM, 'AthenaK dump (one run, one time)',
             ['dhj.hydro_w.NNNNN.bin / dhj.mhd_w_bcc.NNNNN.bin',
              'cubed sphere: 6 x 32 x 32 columns x 120 radial cells',
              'dens [g/cm3], eint [erg/cm3],', 'velx, vely, velz = (v_r, v_xi, v_eta) [cm/s]',
              'rotating (tidally locked) frame'])
    b2 = box(ax, XM, bottom(b1) - G, WM, 'Cell state on the native grid (no remap)',
             ['T [K], p from (rho, eint); cells from p < 1 bar outward',
              'V = v_r r + v_xi e_xi + v_eta e_eta + Omega z x r',
              'per species: n(X I)/U(T) by Saha, local condensation,',
              'removed at p < 1e-6 bar; continuum at 9 nodes'])
    b3 = box(ax, XM, bottom(b2) - G, WM, 'Synthetic transit spectra  spec_<tag>_pc6.npz',
             ['excess absorption, 29 exposures x 2 limbs x 661 399 px',
              '480-930 nm, d ln(lambda) = 1e-6 (R = 1e6)',
              'planet rest frame, noise-free',
              'one file per species (Fe, V, Cr, Ca, Mg) and mode'])
    b4 = box(ax, XM, bottom(b3) - G, WM, 'CCF per exposure and limb',
             ['29 x 2 x 401 lags (+-60 km/s, 0.30 km/s steps)',
              'Fe, Cr: also weak-line and strong-line CCFs'])
    b5 = box(ax, XM, bottom(b4) - G, WM, 'Kp - v_sys map  M_full',
             ['201 Kp (Kp0 +- 100 km/s; Kp0 = 169.3) x 801 v_sys (+-40 km/s)'])
    b6 = box(ax, XM, bottom(b5) - G, WM, 'v_sys per signal [km/s]',
             ['Fe weak, Fe strong, V, Cr weak, Cr strong, Ca, Mg',
              'planet rest frame (systemic 0); "wind" = -v_sys'])
    b7 = box(ax, XM, bottom(b6) - G, WM, 'RV comparison (kelt20b page)',
             ['figs/kelt20b_rv_table.txt, kelt20b_rv_species.png',
              'chi2_ref, amplitude a, Fe weak - Fe strong'], kind='out')
    main = [b1, b2, b3, b4, b5, b6, b7]
    ops = [['fe3d.load', 'csio.read_dump, EOS.invert,', 'csio.geometry, csio.radii'],
           ['fe3d.one_phase', '(GPU: fe3d_gpu.run_phases)', '29 phases x rays x lines'],
           ['ana.ccf', 'hipass, LSF 3.53 km/s,', 'CCF with pRT template'],
           ['ana.kpvsys', 'shift (Kp0 - Kp) sin 2 pi phi,', 'sum 27 in-transit exposures'],
           ['rvload.g2d', '2-D Gaussian + offset fit', '(Fig. 8: ana.kpmarg median)'],
           ['rvcmp.stats', 'vs De Lia+26 Table 1,', 'offset prior 0.7 km/s']]
    for a, b, op in zip(main[:-1], main[1:], ops):
        y0, y1 = bottom(a), b[1]
        arrow(ax, (XM, y0), (XM, y1))
        oplabel(ax, XM + 0.12, 0.5*(y0 + y1), op)
    # inputs on the left, dashed into the arrows
    inputs = [(0, 'run EOS table', ['eos_1x_caltechgrid.txt', 'comptab_1x (n_e, H2, mu)'], 'comptab.cpp'),
              (1, 'line data', ['Kurucz gfall lines,', 'Kurucz level sums U(T)'], None),
              (2, 'pRT 3.4.0 templates', ['2250 K isothermal,', 'one per species'], None),
              (5, 'De Lia+26 Table 1', ['7 observed v_sys'], None)]
    for i, t, ln, _ in inputs:
        y0, y1 = bottom(main[i]), main[i + 1][1]
        yc = 0.5*(y0 + y1)
        h = bh(ln)
        bb = box(ax, XL, yc + h/2, WL, t, ln, kind='input')
        arrow(ax, (XL + WL/2, yc), (XM - 0.05, yc), color=STY['input'][1], ls='--', lw=1.2)
    # vcal branch on the right
    r1 = box(ax, XR, b3[1] + 0.2, WR, 'vcal spectra',
             ['same trace, but v_LOS', 'replaced by v(log p)', '= -50 (2 - log p)/12 km/s'])
    arrow(ax, (XM + WM/2, bottom(b2) + 0.35), (XR, r1[1]), rad=-0.25)
    ax.text(XM + WM/2 + 0.15, bottom(b2) + 0.62, 'fe3d key vcal=1', fontsize=FS, family=MONO,
            color='#8b1a1a')
    r2 = box(ax, XR, bottom(r1) - 1.25, WR, 'CCF peak v_c',
             ['Kp0 row, Gaussian fit', '(kp0_full peak)'])
    arrow(ax, (XR, bottom(r1)), (XR, r2[1]))
    oplabel(ax, XR - 1.4, 0.5*(bottom(r1) + r2[1]), ['ana.py (same)', 'pRT templates'])
    r3 = box(ax, XR, bottom(r2) - 1.15, WR, 'probed pressure',
             ['log p = 2 + 12 v_c / 50', '(fig8.py, rvload.load)'])
    arrow(ax, (XR, bottom(r2)), (XR, r3[1]))
    r4 = box(ax, XR, bottom(r3) - 2.6, WR, 'Fig. 8 analogue',
             ['points (-v_sys, log p)', 'kelt20b_fig8_*_prt.png', '+ limb curve (limbprof.py)'],
             kind='out')
    arrow(ax, (XR, bottom(r3)), (XR, r4[1]))
    arrow(ax, (XM + WM/2, b6[1] - b6[3]/2), (XR - WR/2, r4[1] - r4[3]/2), rad=-0.1)
    ax.text(XM + WM/2 + 0.1, b6[1] - b6[3]/2 + 0.12, 'Kp-marg median', fontsize=FS, color='#333333')
    save(fig, 'overview')


# ------------------------------------------------------------------------------------- 2. geometry
def geometry():
    W, H = 11.0, 5.9
    fig, ax = canvas(W, H)
    # left: planet frame seen from the orbital pole (+z)
    cx, cy, R = 2.6, 2.95, 1.25
    ax.add_patch(Circle((cx, cy), R, fc='#f3e3c8', ec='#7a5a20', lw=1.3))
    ax.add_patch(Circle((cx, cy), R*1.18, fc='none', ec='#7a5a20', lw=0.8, ls=':'))
    ax.text(cx, cy + R*1.18 + 0.12, 'traced shell: 1 bar ... outer boundary', ha='center', fontsize=FS)
    arrow(ax, (cx - R*1.35, cy), (cx - R*2.0, cy), color='#d08000', lw=2)
    ax.text(cx - R*1.67, cy + 0.2, 'to star', ha='center', fontsize=FS, color='#d08000')
    ax.text(cx - R + 0.1, cy - 0.15, 'sub-\nstellar\n(-x)', fontsize=8.5, va='top')
    for ph, c, lab in ((-0.0212, '#2b5c9e', 'phi = -0.021 (T1)'), (0.0, '#000000', 'phi = 0'),
                       (0.0212, '#b23b3b', 'phi = +0.021 (T4)')):
        a = 2*np.pi*ph*6          # exaggerated x6 for visibility
        ob = np.array([np.cos(a), -np.sin(a)])
        arrow(ax, (cx + ob[0]*R*1.25, cy + ob[1]*R*1.25), (cx + ob[0]*R*1.95, cy + ob[1]*R*1.95),
              color=c, lw=1.6)
        ax.text(cx + ob[0]*R*2.02, cy + ob[1]*R*2.02, 'n_obs, ' + lab, fontsize=FS, color=c,
                va='center')
    ax.text(cx + R*1.15, cy + R*1.75, '(angles x6 for clarity)', fontsize=8.5, color='#555555')
    ax.text(cx, cy + 0.55, 'morning limb (+y)', ha='center', fontsize=FS)
    ax.text(cx, cy - 0.7, 'evening limb (-y)', ha='center', fontsize=FS)
    ax.annotate('', (cx - 0.35, cy + 0.15), (cx + 0.35, cy + 0.15),
                arrowprops=dict(arrowstyle='-|>', connectionstyle='arc3,rad=0.6', color='#555555'))
    ax.text(cx, cy - 0.05, r'$\Omega\,\hat z\times\vec r$', ha='center', fontsize=FS, color='#555555')
    ax.text(0.25, H - 0.35, 'planet frame, seen from +z (orbit normal)', fontsize=FT, weight='bold')
    ax.text(0.25, 0.55, 'n_obs = (cos 2 pi phi, -sin 2 pi phi, 0): in the orbital plane (edge-on);',
            fontsize=FS)
    ax.text(0.25, 0.28, 'v_LOS = -V . n_obs (+ = redshift); the z component of V never enters.',
            fontsize=FS)
    # right: sky plane
    ox, oy, S = 9.0, 2.75, 1.4        # stellar disc radius S [in]
    ax.text(7.0, H - 0.35, 'sky plane (stellar radii)', fontsize=FT, weight='bold')
    ax.add_patch(Circle((ox, oy), S, fc='#fff4c2', ec='#c79a00', lw=1.3))
    kp = 0.1142
    aor, b = 7.466, 0.504
    ph = np.linspace(-0.02124631, 0.02124631, 29)
    xs, ys = aor*np.sin(2*np.pi*ph), b*np.cos(2*np.pi*ph)
    for k, (x, y) in enumerate(zip(xs, ys)):
        ec = '#999999' if k in (0, 28) else '#2b5c9e'
        ax.add_patch(Circle((ox + x*S, oy + y*S), kp*S, fc='none', ec=ec, lw=0.7))
    ax.plot(ox + xs*S, oy + ys*S, '-', color='#2b5c9e', lw=0.6)
    # ray annulus inset around mid-transit planet
    px, py = ox, oy + b*S
    th = np.deg2rad(np.arange(0, 360, 20))
    for t in th:
        ax.plot([px + 0.8*kp*S*np.cos(t), px + 1.25*kp*S*np.cos(t)],
                [py + 0.8*kp*S*np.sin(t), py + 1.25*kp*S*np.sin(t)], color='#b23b3b', lw=0.6)
    ax.annotate('rays: theta every 2 deg,\nb = 2 per radial cell;\nused if the ray centre is on the disc',
                (px + 1.25*kp*S, py + 0.1), (ox - 0.9*S, oy + 1.5*S), fontsize=FS, va='center',
                arrowprops=dict(arrowstyle='-', color='#b23b3b', lw=0.8))
    ax.text(ox, oy - S - 0.3, '29 exposures T1..T4 (grey: T1, T4, zero depth, left out of the map)',
            ha='center', fontsize=FS)
    ax.text(ox, oy - S - 0.57, 'planet centre at (a/R* sin 2 pi phi, b cos 2 pi phi) from the star centre;',
            ha='center', fontsize=FS)
    ax.text(ox, oy - S - 0.84, 'a/R* 7.466, b 0.504, Rp/R* 0.114; uniform disc, no stellar lines, no RM',
            ha='center', fontsize=FS)
    save(fig, 'geometry')


# ------------------------------------------------------------------------------------- 3. ray trace
def raytrace():
    W, H = 11.0, 10.4
    fig, ax = canvas(W, H)
    frames = [('for each dump x species (Fe, V, Cr, Ca, Mg) x mode (wind, vcal):  one fe3d_gpu job',
               'run/gstep.sh -> run/prod.sh -> fe3d.py gpu=1 nph=29 pcuts=1e-6,0', 0.2, 10.2, 1.0),
              ('for each of 29 phases, phi = linspace(-phi14, +phi14), phi14 = 0.02125:  fe3d.one_phase',
               'n_obs(phi) and star position; the planet is not moved (orbital motion enters via Kp only)',
               0.45, 9.55, 2.15),
              ('for each ray: theta = 1, 3, ..., 359 deg x b = 2 per radial cell, ray centre on the star',
               'ray area = b db dtheta; morning limb if cos theta > 0, else evening', 0.7, 8.9, 3.3),
              ('for each sample along the ray, every ds = 5e7 cm:  fe3d.ray_one',
               'nearest column by direction (KD tree on unit vectors), linear interpolation in r',
               0.95, 8.25, 4.65)]
    cols = ['#f6f8fc', '#eef3fa', '#e5edf8', '#dce7f6']
    for k, (t, sub, x0, y1, y0) in enumerate(frames):
        ax.add_patch(FancyBboxPatch((x0, y0), W - 2*x0, y1 - y0, boxstyle='round,pad=0,rounding_size=0.1',
                                    fc=cols[k], ec='#2b5c9e', lw=1.1))
        ax.text(x0 + 0.15, y1 - 0.2, t, fontsize=FS, weight='bold', va='center')
        ax.text(x0 + 0.15, y1 - 0.2 - LH, sub, fontsize=FS, va='center', color='#333333')
    st = box(ax, 5.5, 7.6, 5.2, 'sample state',
             ['T, log p, v_LOS = -(V . n_obs)   (vcal: -50 (2 - log p)/12 km/s)',
              'w = n(X I)/U(T),  n_P = n_H + n_H2 + n_He'])
    li = box(ax, 3.3, 6.25, 4.0, 'line opacity  tau_line(lambda)',
             ['every Kurucz line of X I, 480-930 nm', 'thermal Gaussian core (species mass)',
              '+ Lorentz wings (radiative + vdW),', 'all shifted by v_LOS of the sample;',
              'lines with peak tau < 1e-4 dropped'])
    co = box(ax, 7.7, 6.25, 4.0, 'continuum  tau_c(lambda)',
             ['H- bound-free + free-free,', 'Rayleigh H2, He, H', '(9 nodes in ln lambda), no CIA;',
              'ray skipped if tau_c > 15', ''])
    for q in (li, co):
        arrow(ax, (5.5 + (q[0] - 5.5)*0.5, bottom(st)), (q[0], q[1]))
    r = box(ax, 5.5, 4.4, 8.2, 'per ray and wavelength pixel',
            ['add  area x exp(-tau_c) (1 - exp(-tau_line))  to the morning or evening spectrum;',
             'line species removed at p < 1e-6 bar (pc6, used) or kept (pc0, check)'])
    for q in (li, co):
        arrow(ax, (q[0], bottom(q)), (5.5 + (q[0] - 5.5)*0.5, r[1]))
    ph = box(ax, 5.5, 3.05, 8.2, None, ['after all rays: divide by pi R*^2 -> 2 limb spectra of this exposure'],
             h=0.45)
    arrow(ax, (5.5, bottom(r)), (5.5, ph[1]))
    o = box(ax, 5.5, 1.95, 8.2, 'spec_<tag>_pc6.npz',
            ['spec (29, 2, 661 399) float32; W (template-weighted absorption) and p_tan per ray'],
            kind='out')
    arrow(ax, (5.5, bottom(ph)), (5.5, o[1]))
    save(fig, 'raytrace')


# ------------------------------------------------------------------------------------- 4. CCF -> RV
def ccf_rv():
    W, H = 11.0, 9.6
    fig, ax = canvas(W, H)
    XM = 3.6
    a = box(ax, XM, H - 0.25, 4.6, 'spectrum F(lambda) of one exposure, one limb',
            ['spec_<tag>_pc6.npz, R = 1e6, planet rest frame'])
    b = box(ax, XM, bottom(a) - 0.75, 4.6, 'processed spectrum',
            ['fe_core.hipass: minus the smoothed running', 'minimum over 1001 px (300 km/s);',
             'Gaussian LSF, FWHM 3.53 km/s (MAROON-X)'])
    arrow(ax, (XM, bottom(a)), (XM, b[1]))
    oplabel(ax, XM + 0.12, 0.5*(bottom(a) + b[1]), ['ana.ccf'])
    # template branch on the right
    XT = 8.4
    t0 = box(ax, XT, H - 0.25, 4.4, 'pRT 3.4.0 template of species X',
             ['transit depth with X minus without X,', '2250 K isothermal, Saha neutral X,',
              'g 1780 cm/s2, Rp 1.735 RJ (prtcalib.template_raw)'], kind='input')
    t1 = box(ax, XT, bottom(t0) - 0.7, 4.4, 'T(lambda): same hipass + LSF, clipped at 0',
             ['ana.template (DHJ_TMPL = template_prt_X.npz)'])
    arrow(ax, (XT, bottom(t0)), (XT, t1[1]))
    yb = bottom(t1) - 0.55
    ta = box(ax, XT - 1.5, yb, 1.4, 'all lines', ['V, Ca, Mg,', 'Fe, Cr'], h=bh(['', '', '']))
    ts = box(ax, XT, yb, 1.4, 'strong', ['T x mask', 'Fe, Cr'], h=bh(['', '', '']))
    tw = box(ax, XT + 1.5, yb, 1.4, 'weak', ['T x (1 - mask)', 'Fe, Cr'], h=bh(['', '', '']))
    for q in (ta, ts, tw):
        arrow(ax, (XT + (q[0] - XT)*0.4, bottom(t1)), (q[0], q[1]))
    ax.text(XT, bottom(ts) - 0.22, 'mask: T > 0.3 max(T), widened by +-4 FWHM', ha='center',
            fontsize=FS)
    ax.text(XT, bottom(ts) - 0.22 - LH, '(DHJ_TMASK, DHJ_TTHR=0.3, DHJ_TWID=4)', ha='center',
            fontsize=FS, family=MONO, color='#8b1a1a')
    c = box(ax, XM, bottom(b) - 1.0, 4.6, 'CCF(v) per exposure, both limbs summed',
            ['sum F(lambda) T(lambda/(1+v/c)) / sum T', 'lags +-60 km/s, 1 px = 0.2998 km/s'])
    arrow(ax, (XM, bottom(b)), (XM, c[1]))
    arrow(ax, (ta[0] - 0.7, bottom(ta) + 0.15), (XM + 2.3, c[1] - c[3]/2))
    d = box(ax, XM, bottom(c) - 1.0, 4.6, 'Kp - v_sys map',
            ['M(Kp, v) = sum over 27 exposures of', 'CCF_k(v - (Kp0 - Kp) sin 2 pi phi_k)',
             '(T1, T4 excluded: zero depth; equal weights)'])
    arrow(ax, (XM, bottom(c)), (XM, d[1]))
    oplabel(ax, XM + 0.12, 0.5*(bottom(c) + d[1]), ['ana.kpvsys'])
    # three estimators
    ye = bottom(d) - 0.9
    E = [(1.55, 'g2d', ['2-D Gaussian + offset', '+-60 Kp, +-15 km/s', 'around the map max'],
          'rvload.g2d', 'RV table, kelt20b page'),
         (4.85, 'kpm', ['Kp-marginalised median', 'row fits, Kp 119-219,', 'weights exp(S^2/2)'],
          'ana.kpmarg', 'Fig. 8 x-axis, shear'),
         (8.15, 'kp0', ['Kp0 row only,', 'Gaussian + offset,', '+-12 km/s of the max'],
          'ana.metrics', 'vcal -> probed log p')]
    for x, t, ln, fn, use in E:
        e = box(ax, x, ye, 3.0, t, ln)
        arrow(ax, (XM + (x - XM)*0.5, bottom(d)), (x, e[1]))
        ax.text(x, bottom(e) - 0.22, fn, ha='center', fontsize=FS, family=MONO, color='#8b1a1a')
        u = box(ax, x, bottom(e) - 0.45, 3.0, None, [use], kind='out', h=0.42)
    ax.text(0.25, bottom(u) - 0.3, 'Signals without a peak are dropped: |v_sys| > 20 km/s or vcal log p outside -7..-1 '
            '(rvcmp.model, fig8.py).', fontsize=FS)
    save(fig, 'ccf_rv')


# ------------------------------------------------------------------------------------- 5. two RVs
def two_rv():
    W, H = 11.0, 7.0
    fig, ax = canvas(W, H)
    top = box(ax, 5.5, H - 0.25, 4.4, 'AthenaK dump', ['rho, T, p, V (+ Omega z x r)'])
    xs = [1.85, 5.5, 9.15]
    heads = [('CCF peak (what is measured)', ['fe3d wind spectra', '-> ana -> Kp-v_sys map',
                                             '-> v_sys of each signal']),
             ('vcal (where it is measured)', ['fe3d with v(log p) injected:', '-50 (2 - log p)/12 km/s',
                                              '-> v_c -> log p = 2 + 12 v_c/50']),
             ('limb wind (what the flow is)', ['limbprof.py, mid-transit:', '|x| < sin 15 deg, area mean',
                                               'of v_LOS in 0.1-dex log p bins'])]
    hb = []
    for x, (t, ln) in zip(xs, heads):
        q = box(ax, x, bottom(top) - 0.8, 3.4, t, ln)
        hb.append(q)
        arrow(ax, (5.5 + (x - 5.5)*0.35, bottom(top)), (x, q[1]))
    res = [('v_sys per signal [km/s]', ['e.g. hydro 130 rot, Fe weak', '-7.54 (kpm), -7.52 (g2d)']),
           ('log p_probed per signal', ['e.g. hydro 130 rot, Fe weak', '-3.85']),
           ('-<v_LOS>(log p) curve', ['morning, evening, both;', 'also v_rms of the horizontal wind'])]
    rb = []
    for x, (t, ln), q in zip(xs, res, hb):
        r = box(ax, x, bottom(q) - 0.6, 3.4, t, ln)
        rb.append(r)
        arrow(ax, (x, bottom(q)), (x, r[1]))
    f = box(ax, 5.5, bottom(rb[0]) - 0.75, 7.2, 'Fig. 8 analogue (plot/fig8.py)',
            ['point = (-v_sys, log p_probed) of each signal; line = -<v_LOS>(log p) at the limb',
             'they agree only if one CCF peak equals the local limb wind at one pressure'], kind='out')
    for x, r in zip(xs, rb):
        arrow(ax, (x, bottom(r)), (5.5 + (x - 5.5)*0.55, f[1]))
    ax.text(0.25, bottom(f) - 0.35, 'The RV-only comparison (rvcmp.py) uses the left column alone; vcal pressures and the '
            'limb curve are diagnostics.', fontsize=FS)
    save(fig, 'two_rv')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if PNG:
        os.makedirs(PNG, exist_ok=True)
    overview()
    geometry()
    raytrace()
    ccf_rv()
    two_rv()
