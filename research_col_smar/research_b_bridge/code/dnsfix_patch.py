import sys, os, importlib.util
import numpy as np
HERE=os.environ.get("BB_CODE_DIR","./code")   # путь к research_b_bridge/code
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
p4 = load("p4mod","p4_dns_les.py")

class DNSfix(p4.DNS):
    """Identical engine except nl(): all four (kx,ky) quadrants are kept and the 3/2-padding
    normalisation is applied (so that nl() equals the exact dealiased P[-(u.grad)u])."""
    def __init__(self, *a, scale_fix=True, **k):
        super().__init__(*a, **k); self.scale_fix = scale_fix
    def nl(self, uh):
        n, npad, crit = self.n, self.np, self.crit            # crit = 16, keep |k| <= crit
        src = np.r_[0:crit+1, n-crit:n]
        dst = np.r_[0:crit+1, npad-crit:npad]
        kz = np.arange(crit+1)
        sc = (npad/n)**3 if self.scale_fix else 1.0
        def pad(comp):
            out = np.zeros((npad, npad, npad//2+1), dtype=complex)
            out[np.ix_(dst, dst, kz)] = comp[np.ix_(src, src, kz)]
            return out
        def phys(comp):
            return np.fft.irfftn(pad(comp), s=(npad,)*3, axes=(0,1,2))*sc
        up = np.stack([phys(uh[a]) for a in range(3)])
        nl_p = np.zeros((3, npad, npad, npad))
        for a in range(3):
            for b in range(3):
                nl_p[b] -= up[a]*phys(1j*self.kv(a)*uh[b])
        fh = np.fft.rfftn(nl_p, axes=(1,2,3))/ (sc if self.scale_fix else 1.0)
        out = np.zeros_like(uh)
        out[np.ix_(range(3), src, src, kz)] = fh[np.ix_(range(3), dst, dst, kz)]
        div = (self.kx*out[0]+self.ky*out[1]+self.kz*out[2])/self.k2e
        return np.stack([out[a]-self.kv(a)*div for a in range(3)])
