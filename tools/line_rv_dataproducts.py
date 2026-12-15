"""Data-product figures of the line-RV pipeline page (source/line_rv_pipeline.rst).

KELT-20b 1.0 M_J hydro, dump 00260 (130.0 rotations), species Fe, pRT 3.4.0 templates. Run on a machine with
the dhjprt code (fe_core, csio) and copies of the run files in W:
  dhj.hydro_w.00260.bin, eos_1x_caltechgrid.txt, spec_k20h260_Fe_wind_pc6.npz, template_prt_Fe.npz,
  ana_k20h260_Fe_wind_pc6{,_weak,_strong}.npz, limb_k20h260.npz, kelt20b_rv_table.txt,
  kelt20b_fig8_hyd130_mhd100_prt.txt
    python line_rv_dataproducts.py W CODEDIR OUTDIR
-> OUTDIR/dp1_model.png ... dp7_two_rv.png
"""
import os
import sys
import numpy as np

W, CODE, OUT = sys.argv[1:4]
os.environ.update(DHJ_SP='Fe', DHJ_LAM='480,930', DHJ_TMPL=os.path.join(W, 'template_prt_Fe.npz'))
sys.path.insert(0, CODE)
import fe_core as F   # noqa: E402
import csio           # noqa: E402
import matplotlib     # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt                  # noqa: E402
from scipy.ndimage import binary_dilation        # noqa: E402
from scipy.optimize import curve_fit             # noqa: E402
from scipy.signal import find_peaks              # noqa: E402

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titlesize': 11,
                     'axes.labelsize': 11, 'legend.fontsize': 9.5, 'xtick.direction': 'in',
                     'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True,
                     'axes.linewidth': 1.0, 'savefig.dpi': 150})
RJ = 7.1492e9
CKM = 2.99792458e5
LSF = 3.53
KP0 = 169.334
NPIX = 661399
LAM = np.exp(np.log(480e-7) + 1e-6*np.arange(NPIX))*1e7          # vacuum nm
VL = F.DV/1e5*np.arange(-200, 201)                                 # CCF lags [km/s]
VSG = np.arange(-40, 40.001, 0.1)
KPG = np.arange(KP0 - 100, KP0 + 100.01, 1.0)
IMID = 14                                                          # mid-transit exposure
C_MOR, C_EVE, C_ALL = '#2b7bba', '#d6604d', '#222222'
os.makedirs(OUT, exist_ok=True)


def lab(ax, s):
    ax.text(0.015, 0.97, s, transform=ax.transAxes, ha='left', va='top', fontsize=11, weight='bold')


def gauss(x, A, mu, s, c):
    return A*np.exp(-0.5*((x - mu)/s)**2) + c


def gfit(v, y, v0, hw=12.0):
    m = np.abs(v - v0) < hw
    p, _ = curve_fit(gauss, v[m], y[m], p0=[y[m].max() - y[m].min(), v0, 3.0, y[m].min()], maxfev=20000)
    return p


def proc(spec):
    """ana.ccf processing: hipass, then the MAROON-X Gaussian LSF."""
    return np.convolve(F.hipass(spec.astype(np.float64)), F.lsf_kernel(LSF), mode='same')


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.png'), bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)


spec_npz = np.load(os.path.join(W, 'spec_k20h260_Fe_wind_pc6.npz'))
PH = spec_npz['phases']
ANA = {k: np.load(os.path.join(W, 'ana_k20h260_Fe_wind_pc6%s.npz' % s), allow_pickle=True)
       for k, s in (('all', ''), ('weak', '_weak'), ('strong', '_strong'))}
TRAW = np.load(os.path.join(W, 'template_prt_Fe.npz'))['raw']
TB = np.maximum(F.template_hp(LSF), 0)
HI = binary_dilation(TB > 0.3*TB.max(), np.ones(2*int(4*LSF*1e5/F.DV) + 1, bool))   # strong mask (ana.template)


# --------------------------------------------------------------------------------- 1. the 3-D model
def fig_model():
    raw = csio.read_dump(os.path.join(W, 'dhj.hydro_w.00260.bin'))
    mb = raw['mb_data']
    rho = np.asarray(mb['dens'], float)
    T, p = csio.EOS(os.path.join(W, 'eos_1x_caltechgrid.txt')).invert(rho, np.asarray(mb['eint'], float))
    rf, rc = csio.radii(raw)
    X, EXI, EET, _ = csio.geometry(raw)
    vr, v2, v3 = [np.asarray(mb[k], float) for k in ('velx', 'vely', 'velz')]
    om = 2.093263e-5
    Vx = vr*X[..., 0:1] + v2*EXI[..., 0:1] + v3*EET[..., 0:1] - om*rc*X[..., 1:2]
    vlos = -Vx/1e5                                       # observer along +x (mid-transit), + = redshift
    nc, nr = X[..., 0].size, rc.size
    Xc = X.reshape(nc, 3)
    eq = np.flatnonzero(np.abs(Xc[:, 2]) < 0.03)         # equatorial columns (|lat| < 1.7 deg)
    lon = np.degrees(np.arctan2(-Xc[eq, 1], -Xc[eq, 0]))  # 0 = substellar (-x), east (rotation) > 0
    o = np.argsort(lon)
    eq, lon = eq[o], lon[o]
    lp = np.log10(p.reshape(nc, nr)/1e6)
    LG = np.linspace(-7.5, 0.0, 151)
    Tm = np.array([np.interp(LG, lp[c][::-1], T.reshape(nc, nr)[c][::-1]) for c in eq])
    Vm = np.array([np.interp(LG, lp[c][::-1], vlos.reshape(nc, nr)[c][::-1]) for c in eq])

    def ray(sgn, ptan):
        """equatorial ray at the +y (sgn 1, morning) or -y (sgn -1, evening) limb with tangent pressure ptan:
        (lon, log p) along its path, from the terminator column profile."""
        k = eq[np.argmin(np.abs(lon + 90*sgn))]
        rt = np.interp(-ptan, -lp[k], rc)
        xs = np.linspace(-rc[-1], rc[-1], 4001)
        r = np.hypot(xs, rt)
        ln = np.degrees(np.arctan2(-sgn*rt, -xs))
        out = []
        for l_, r_ in zip(ln, r):
            c = eq[np.argmin(np.abs(((lon - l_ + 180) % 360) - 180))]
            out.append(np.interp(r_, rc, lp[c]) if r_ <= rc[-1] else np.nan)
        return ln, np.array(out)

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), constrained_layout=True, sharey=True)
    for ax, Z, cm, lab_, vl in ((axs[0], Tm, 'inferno', 'T [K]', (1000, 4500)),
                                (axs[1], Vm, 'RdBu_r', 'v$_{LOS}$ at mid-transit [km/s]', (-10, 10))):
        im = ax.pcolormesh(lon, LG, Z.T, cmap=cm, vmin=vl[0], vmax=vl[1], shading='nearest', rasterized=True)
        fig.colorbar(im, ax=ax, label=lab_, pad=0.01)
        for sgn in (1, -1):
            for q, ls in ((-3, '-'), (-5, '--')):
                ln, lq = ray(sgn, q)
                ax.plot(ln, lq, color='#00c060', lw=1.6, ls=ls)
            ax.axvline(-90*sgn, color='w' if cm == 'inferno' else '0.3', lw=0.7, ls=':')
        ax.axhline(-6, color='0.6', lw=0.8, ls='-.')
        ax.set_xlim(-180, 180)
        ax.set_xticks([-180, -90, 0, 90, 180])
        ax.set_ylim(0, -7.5)
        ax.set_xlabel('longitude [deg]  (0 = substellar, east > 0)')
    axs[0].set_ylabel('log$_{10}$ p [bar]')
    axs[0].text(-90, -0.2, 'morning\nterminator', ha='center', va='bottom', color='w', fontsize=9)
    axs[0].text(90, -0.2, 'evening\nterminator', ha='center', va='bottom', color='w', fontsize=9)
    axs[0].text(178, -6.05, 'species cut 1e-6 bar', ha='right', va='bottom', color='0.85', fontsize=8.5)
    axs[0].set_title('equatorial slice, temperature', loc='left', fontsize=10)
    axs[1].set_title('line-of-sight velocity incl. rotation (+ = away from observer)', loc='left',
                     fontsize=10)
    axs[1].plot([], [], color='#00c060', lw=1.6, label='ray, p$_{tan}$ = 1e-3 bar')
    axs[1].plot([], [], color='#00c060', lw=1.6, ls='--', label='ray, p$_{tan}$ = 1e-5 bar')
    axs[1].legend(loc='lower center', fontsize=8.5, framealpha=0.9)
    lab(axs[0], '(a)')
    lab(axs[1], '(b)')
    save(fig, 'dp1_model')
    k = eq[np.argmin(np.abs(lon + 90))]
    print('model: morning-terminator column lon %.1f; v_LOS there at log p -3/-5: %.2f/%.2f km/s' % (
        lon[np.argmin(np.abs(lon + 90))], np.interp(3, -lp[k], vlos.reshape(nc, nr)[k]),
        np.interp(5, -lp[k], vlos.reshape(nc, nr)[k])))


# --------------------------------------------------------------------------------- 2. one spectrum
L0, L1 = 526.0, 528.0


def window():
    return (LAM > L0) & (LAM < L1)


def line_centres():
    m = window()
    idx = np.flatnonzero(m)
    pk, _ = find_peaks(TB[idx], height=0.01*TB.max(), distance=30)
    return idx[pk]


def fig_spectrum():
    m = window()
    sp = spec_npz['spec'][IMID]                          # (2 limbs, NPIX)
    tot = sp.sum(0)
    pr = proc(tot)
    pk = line_centres()
    j = pk[np.argmax(TB[pk])]                            # strongest line in the window
    fig = plt.figure(figsize=(11, 7.4), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[2.1, 1])
    a = fig.add_subplot(gs[0, 0])
    b = fig.add_subplot(gs[1, 0], sharex=a)
    c = fig.add_subplot(gs[:, 1])
    a.plot(LAM[m], tot[m]*1e6, color=C_ALL, lw=0.8)
    b.plot(LAM[m], pr[m]*1e6, color=C_ALL, lw=1.0)
    for ax in (a, b):
        for k in pk:
            ax.axvline(LAM[k], color='0.6', lw=0.7, ls=':', zorder=0)
    a.set_ylabel('excess absorption [ppm]')
    b.set_ylabel('after high-pass + LSF [ppm]')
    b.set_xlabel('vacuum wavelength [nm]')
    a.set_title('mid-transit exposure (phase 0), both limbs, R = 10$^6$ (dotted: Fe I rest wavelengths)',
                loc='left', fontsize=10)
    lab(a, '(a)')
    lab(b, '(b)')
    # velocity view of the strongest line
    v = CKM*(LAM/LAM[j] - 1)
    w = np.abs(v) < 32
    c.plot(v[w], sp[0][w]*1e6, color=C_MOR, lw=1.0, label='morning limb, R = 10$^6$')
    c.plot(v[w], sp[1][w]*1e6, color=C_EVE, lw=1.0, label='evening limb, R = 10$^6$')
    c.plot(v[w], tot[w]*1e6, color=C_ALL, lw=1.0, label='both limbs, R = 10$^6$')
    c.plot(v[w], pr[w]*1e6, color=C_ALL, lw=2.0, ls='--', label='both, high-pass + LSF')
    p_ = gfit(v[w], pr[w], v[w][np.argmax(pr[w])], 12.0)
    c.axvline(0, color='0.5', lw=0.8)
    c.axvline(p_[1], color='#7b3294', lw=1.2)
    c.annotate('', (p_[1], p_[0]*1e6*0.55), (0, p_[0]*1e6*0.55),
               arrowprops=dict(arrowstyle='-|>', color='#7b3294'))
    c.text(1.0, p_[0]*1e6*0.58, 'Doppler shift\n%+.1f km/s' % p_[1], ha='left', va='bottom', color='#7b3294',
           fontsize=10)
    c.set_xlabel('velocity from %.3f nm rest [km/s]' % LAM[j])
    c.set_ylabel('[ppm]')
    c.set_xlim(-30, 30)
    c.legend(loc='lower left', fontsize=8.5)
    lab(c, '(c)')
    save(fig, 'dp2_spectrum')
    print('spectrum: strongest line %.4f nm, processed-line Gaussian centre %+.2f km/s, max raw %.0f ppm'
          % (LAM[j], p_[1], tot[m].max()*1e6))


# --------------------------------------------------------------------------------- 3. template + mask
def fig_template():
    m = window()
    fig, axs = plt.subplots(2, 1, figsize=(11, 6.6), constrained_layout=True)
    a, b = axs
    th = 0.3*TB.max()
    a.plot(LAM, TB*1e6, color=C_ALL, lw=0.4, rasterized=True)
    a.axhline(th*1e6, color='#e08214', lw=1.0, ls='--')
    a.text(925, th*1e6*1.05, '0.3 max', ha='right', va='bottom', color='#e08214', fontsize=9.5)
    a.axvspan(L0, L1, color='#7b3294', alpha=0.25)
    a.set_xlim(480, 930)
    a.set_xlabel('vacuum wavelength [nm]')
    a.set_ylabel('template [ppm]')
    a.set_title('pRT 3.4.0 Fe I template (2250 K isothermal), after high-pass + LSF; '
                'purple band = window of (b)', loc='left', fontsize=10)
    lab(a, '(a)')
    b.plot(LAM[m], TRAW[m]*1e6, color='0.55', lw=0.8, label='raw pRT transit depth (R = 10$^6$)')
    b.plot(LAM[m], TB[m]*1e6, color=C_ALL, lw=1.3, label='after high-pass + LSF (CCF template)')
    hs = HI[m]
    b.fill_between(LAM[m], 0, (TB[m]*1e6).max()*1.05, where=hs, color='#e08214', alpha=0.25, lw=0,
                   label='strong-line mask (> 0.3 max, +-4 FWHM)')
    b.axhline(th*1e6, color='#e08214', lw=1.0, ls='--')
    b.set_xlim(L0, L1)
    b.set_xlabel('vacuum wavelength [nm]')
    b.set_ylabel('template [ppm]')
    b.legend(loc='center left', fontsize=9)
    lab(b, '(b)')
    b.text(0.99, 0.95, 'strong template = T x mask\nweak template = T x (1 - mask)',
           transform=b.transAxes, ha='right', va='top', fontsize=9.5)
    save(fig, 'dp3_template')
    print('template: strong-mask pixel fraction %.3f, fraction of summed T in mask %.3f' % (
        HI.mean(), TB[HI].sum()/TB.sum()))


# --------------------------------------------------------------------------------- 4. one CCF
def fig_ccf():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), constrained_layout=True)
    a, b = axs
    cc = ANA['all']['cc'][IMID]                          # (2, 401)
    for y, col, l_ in ((cc[0], C_MOR, 'morning limb'), (cc[1], C_EVE, 'evening limb'),
                       (cc.sum(0), C_ALL, 'both limbs')):
        a.plot(VL, y*1e6, color=col, lw=1.4 if col == C_ALL else 1.0, label=l_)
    p_ = gfit(VL, cc.sum(0), VL[np.argmax(cc.sum(0))])
    a.axvline(0, color='0.5', lw=0.8)
    a.axvline(p_[1], color='#7b3294', lw=1.2)
    a.text(p_[1] - 2.5, a.get_ylim()[1]*0.9, 'peak %+.2f km/s' % p_[1], ha='right', color='#7b3294')
    a.set_xlabel('velocity lag v [km/s] (planet rest frame)')
    a.set_ylabel('CCF [ppm]')
    a.set_title('Fe, all lines, mid-transit exposure', loc='left', fontsize=10)
    a.legend(loc='upper right', fontsize=9)
    lab(a, '(a)')
    out = []
    for k, col in (('weak', '#1b7837'), ('strong', '#e08214'), ('all', C_ALL)):
        y = ANA[k]['cc'][IMID].sum(0)
        q = gfit(VL, y, VL[np.argmax(y)])
        b.plot(VL, y/y.max(), color=col, lw=1.3, label='Fe %s: peak %+.2f km/s' % (k, q[1]))
        b.axvline(q[1], color=col, lw=0.9, ls='--')
        out.append((k, q[1]))
    b.axvline(0, color='0.5', lw=0.8)
    b.set_xlabel('velocity lag v [km/s] (planet rest frame)')
    b.set_ylabel('CCF / maximum')
    b.set_title('the three Fe templates, same exposure', loc='left', fontsize=10)
    b.legend(loc='upper right', fontsize=9)
    for ax in axs:
        ax.set_xlim(-60, 60)
    lab(b, '(b)')
    save(fig, 'dp4_ccf')
    print('ccf mid exposure: both limbs %+.2f; ' % p_[1] + ', '.join('%s %+.2f' % o for o in out))


# --------------------------------------------------------------------------------- 5. CCF map
def fig_ccfmap():
    cb = ANA['all']['cc'].sum(1)                         # (29, 401)
    edge = np.isclose(np.abs(PH), np.abs(PH).max())
    vs = np.arange(-60, 60.001, 0.3)
    st = np.array([np.interp(vs - KP0*np.sin(2*np.pi*ph), VL, cb[k], left=np.nan, right=np.nan)
                   for k, ph in enumerate(PH)])
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8), constrained_layout=True, sharey=True)
    vmax = np.nanmax(cb)*1e6
    dph = PH[1] - PH[0]
    ext = [None, None, PH[0] - dph/2, PH[-1] + dph/2]
    im = axs[0].imshow(cb*1e6, aspect='auto', origin='lower', cmap='viridis', vmin=0, vmax=vmax,
                       extent=[VL[0], VL[-1]] + ext[2:])
    axs[1].imshow(st*1e6, aspect='auto', origin='lower', cmap='viridis', vmin=0, vmax=vmax,
                  extent=[vs[0], vs[-1]] + ext[2:])
    axs[1].plot(KP0*np.sin(2*np.pi*PH), PH, color='w', lw=1.0, ls='--')
    axs[1].text(KP0*np.sin(2*np.pi*PH[-1]) - 3, PH[-1] - 0.002, 'K$_{p0}$ sin 2$\\pi\\phi$', color='w',
                ha='right', fontsize=9.5)
    for ax in axs:
        for k in np.flatnonzero(edge):
            ax.axhline(PH[k], color='w', lw=0.6, ls=':')
        ax.set_xlim(-60, 60)
        ax.set_xlabel('velocity [km/s]')
    axs[0].set_ylabel('orbital phase $\\phi$')
    axs[0].set_title('as computed: planet rest frame', loc='left', fontsize=10)
    axs[1].set_title('shifted to the stellar rest frame (as observed)', loc='left', fontsize=10)
    fig.colorbar(im, ax=axs, shrink=0.9, label='CCF [ppm]')
    lab(axs[0], '(a)')
    lab(axs[1], '(b)')
    save(fig, 'dp5_ccfmap')


# --------------------------------------------------------------------------------- 6. Kp-vsys
def g2d(M):
    def g2(X, A, k0, v0, sk, sv, c):
        k, v = X
        return A*np.exp(-0.5*((k - k0)/sk)**2 - 0.5*((v - v0)/sv)**2) + c
    i, j = np.unravel_index(np.argmax(np.where(np.abs(VSG)[None, :] < 35, M, -np.inf)), M.shape)
    wk = np.abs(KPG - KPG[i]) <= 60
    wv = np.abs(VSG - VSG[j]) <= 15
    K, V = np.meshgrid(KPG[wk], VSG[wv], indexing='ij')
    Z = M[np.ix_(wk, wv)]
    p, _ = curve_fit(g2, (K.ravel(), V.ravel()), Z.ravel(),
                     p0=[Z.max() - np.median(Z), KPG[i], VSG[j], 30., 4., np.median(Z)], maxfev=20000)
    return p[2], p[1]


OBS = {'weak': (-5.81, 0.46), 'strong': (-0.63, 0.60)}


def fig_kpvsys():
    fig, axs = plt.subplots(2, 2, figsize=(11, 8.0), constrained_layout=True,
                            gridspec_kw=dict(height_ratios=[1.35, 1]))
    res = {}
    for col, k in enumerate(('weak', 'strong')):
        R = ANA[k]
        M = R['M_full']
        vg, kg = g2d(M)
        km = R['kpm_full'].item()
        a = axs[0, col]
        im = a.imshow(M/M.max(), aspect='auto', origin='lower', cmap='viridis', vmin=0, vmax=1,
                      extent=[VSG[0] - 0.05, VSG[-1] + 0.05, KPG[0] - 0.5, KPG[-1] + 0.5])
        a.axhline(KP0, color='w', lw=0.8, ls=':')
        a.axhspan(km['range'][0], km['range'][1], color='w', alpha=0.08)
        a.plot(vg, kg, 'x', color='#ff3030', ms=11, mew=2)
        a.axvline(0, color='w', lw=0.6)
        a.set_xlim(-30, 30)
        a.set_xlabel('v$_{sys}$ [km/s]')
        a.set_ylabel('K$_p$ [km/s]')
        a.set_title('Fe %s: K$_p$ - v$_{sys}$ map (27 exposures)' % k, loc='left', fontsize=10)
        a.text(vg + 1.5, kg - 16, '2-D fit: v$_{sys}$ = %+.2f, K$_p$ = %.0f' % (vg, kg), color='#ff3030',
               fontsize=9.5)
        lab(a, '(%s)' % 'ab'[col])
        b = axs[1, col]
        w = (KPG >= km['range'][0] - 1e-9) & (KPG <= km['range'][1] + 1e-9)
        row = M[w].mean(0)
        r0 = M[np.argmin(np.abs(KPG - KP0))]
        b.plot(VSG, r0/r0.max(), color='0.5', lw=1.0, label='row at K$_{p0}$ = 169.3 km/s')
        b.plot(VSG, row/row.max(), color=C_ALL, lw=1.5, label='mean over K$_p$ 119-219 km/s')
        b.axvline(0, color='0.5', lw=0.8)
        b.axvline(vg, color='#ff3030', lw=1.2, label='2-D fit %+.2f (RV table)' % vg)
        b.axvline(km['q'][1], color='#2b7bba', lw=1.2, ls='--', label='K$_p$-marg. median %+.2f' % km['q'][1])
        o, e = OBS[k]
        b.axvspan(o - e, o + e, color='#e08214', alpha=0.3, lw=0, label='De Lia+26 %+.2f +- %.2f' % (o, e))
        b.set_xlim(-30, 30)
        b.set_ylim(min(0, (row/row.max()).min()) - 0.05, 1.12)
        b.set_xlabel('v$_{sys}$ [km/s] (blue-shift < 0; wind = -v$_{sys}$)')
        b.set_ylabel('normalised CCF')
        b.legend(loc='upper left', fontsize=8.5)
        lab(b, '(%s)' % 'cd'[col])
        b.texts[-1].set_position((0.985, 0.97))
        b.texts[-1].set_ha('right')
        res[k] = (vg, kg, km['q'][1])
    fig.colorbar(im, ax=axs[0, :], shrink=0.9, label='map / map maximum')
    save(fig, 'dp6_kpvsys')
    print('kpvsys:', res)


# --------------------------------------------------------------------------------- 7. two RVs
def table():
    rv = {}
    names = ['Fe weak', 'V', 'Cr weak', 'Ca', 'Cr strong', 'Fe strong', 'Mg']
    for ln in open(os.path.join(W, 'kelt20b_rv_table.txt')):
        if ln.startswith('hydro 130 rot') and ln.split()[3] == 'prt':
            vals = ln.split('|')[0].split()[4:11]
            rv = dict(zip(names, map(float, vals)))
    lp = {}
    for ln in open(os.path.join(W, 'kelt20b_fig8_hyd130_mhd100_prt.txt')):
        if ln.startswith('k20h260') and 'logP' in ln:
            s = ln.split()
            nm = ' '.join(s[1:3]) if s[2] in ('strong', 'weak') else s[1]
            lp[nm] = float(s[s.index('logP') + 1])
    return rv, lp


def fig_two_rv():
    L = np.load(os.path.join(W, 'limb_k20h260.npz'))
    e = L['edges']
    lc = 0.5*(e[1:] + e[:-1])
    rv, lp = table()
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.4), constrained_layout=True,
                            gridspec_kw=dict(width_ratios=[1.25, 1]))
    a, b = axs
    a.plot(L['v_both'], lc, color=C_ALL, lw=1.8, label='model limb: both limbs')
    a.plot(L['v_mor'], lc, color=C_MOR, lw=1.2, label='morning limb')
    a.plot(L['v_eve'], lc, color=C_EVE, lw=1.2, label='evening limb')
    cols = {'Fe weak': '#1b7837', 'Fe strong': '#e08214', 'V': '#7b3294', 'Ca': '#b2182b', 'Mg': '#2166ac',
            'Cr weak': '#5aae61', 'Cr strong': '#fdb863'}
    for nm, v in rv.items():
        if nm in lp:
            a.plot(v, lp[nm], 'o', color=cols[nm], ms=8, mec='k', mew=0.6)
            off = {'Ca': (8, -10), 'Fe weak': (8, 2), 'Mg': (8, 2), 'Fe strong': (8, -9)}.get(nm, (8, -3))
            a.annotate(nm, (v, lp[nm]), xytext=off, textcoords='offset points', fontsize=9)
    a.axvline(0, color='0.6', lw=0.8)
    a.set_ylim(-1.5, -6.5)
    a.set_xlim(-14, 5)
    a.set_xlabel('velocity [km/s]  (+ = redshift)')
    a.set_ylabel('log$_{10}$ p [bar]')
    a.set_title('limb wind <v$_{LOS}$>(p) vs CCF shift of each signal at its vcal pressure',
                loc='left', fontsize=10)
    a.plot([], [], 'o', color='0.7', mec='k', mew=0.6, label='CCF v$_{sys}$ (2-D fit) at vcal log p')
    a.legend(loc='lower left', fontsize=8.5)
    lab(a, '(a)')
    # stacked planet-frame CCF per limb (27 exposures, Kp0)
    cc = ANA['weak']['cc']
    edge = np.isclose(np.abs(PH), np.abs(PH).max())
    out = {}
    for li, col, nm in ((0, C_MOR, 'morning limb only'), (1, C_EVE, 'evening limb only'), (None, C_ALL, 'both')):
        y = (cc[~edge].sum(1) if li is None else cc[~edge, li]).sum(0)
        q = gfit(VL, y, VL[np.argmax(np.where(np.abs(VL) < 35, y, -np.inf))])
        b.plot(VL, y/y.max(), color=col, lw=1.6 if li is None else 1.1, label='%s: %+.2f km/s' % (nm, q[1]))
        b.axvline(q[1], color=col, lw=0.8, ls='--')
        out[nm] = q[1]
    b.axvline(0, color='0.6', lw=0.8)
    b.set_xlim(-40, 30)
    b.set_xlabel('velocity lag v [km/s] (planet rest frame)')
    b.set_ylabel('stacked CCF / maximum')
    b.set_title('Fe weak, sum of 27 exposures at K$_{p0}$', loc='left', fontsize=10)
    b.legend(loc='upper left', fontsize=8.5)
    lab(b, '(b)')
    b.texts[-1].set_position((0.985, 0.97))
    b.texts[-1].set_ha('right')
    save(fig, 'dp7_two_rv')
    i3 = np.argmin(np.abs(lc - lp['Fe weak']))
    print('two_rv: Fe weak v %.2f at log p %.2f; limb both/mor/eve there %.2f/%.2f/%.2f; stacked %s' % (
        rv['Fe weak'], lp['Fe weak'], L['v_both'][i3], L['v_mor'][i3], L['v_eve'][i3], out))


if __name__ == '__main__':
    which = sys.argv[4:] or ['1', '2', '3', '4', '5', '6', '7']
    for k in which:
        {'1': fig_model, '2': fig_spectrum, '3': fig_template, '4': fig_ccf, '5': fig_ccfmap,
         '6': fig_kpvsys, '7': fig_two_rv}[k]()
