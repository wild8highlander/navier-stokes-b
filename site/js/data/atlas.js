// Extracted verbatim from the eight language editions of nsb-lab-multilang.
export const ATLAS = [
 {
  "lang": "Julia",
  "key": "julia",
  "path": "nsb-lab-multilang/julia/nsb_lab_standalone.jl",
  "lines": 6185,
  "code": "function nsb_ic_taylor_green(n::Int)\n    x = nsb_grid(n)\n    u1 = zeros(n, n, n); u2 = zeros(n, n, n); u3 = zeros(n, n, n)\n    sx = [sin(v) for v in x]; cx = [cos(v) for v in x]\n    Threads.@threads for k in 1:n\n        for j in 1:n, i in 1:n\n            u1[i, j, k] = sx[i] * cx[j] * cx[k]\n            u2[i, j, k] = -cx[i] * sx[j] * cx[k]\n        end\n    end\n    return (u1, u2, u3)\nend\n\n\"ABC-поток: точное собственное поле curl (λ = 1).\"\nfunction nsb_ic_abc(n::Int; a = 1.0, b = 1.0, c = 1.0)\n    x = nsb_grid(n)\n    sx = [sin(v) for v in x]; cx = [cos(v) for v in x]\n    u1 = zeros(n, n, n); u2 = zeros(n, n, n); u3 = zeros(n, n, n)\n    Threads.@threads for k in 1:n\n        for j in 1:n, i in 1:n\n            u1[i, j, k] = a * sx[k] + c * cx[j]\n            u2[i, j, k] = b * sx[i] + a * cx[k]\n            u3[i, j, k] = c * sx[j] + b * cx[i]\n        end\n    end\n    return (u1, u2, u3)"
 },
 {
  "lang": "Python",
  "key": "python",
  "path": "nsb-lab-multilang/python/nsb_lab.py",
  "lines": 2781,
  "code": "def ic_taylor_green(n: int) -> list[np.ndarray]:\n    x = grid_1d(n)\n    sx, cx = np.sin(x), np.cos(x)\n    u1 = sx[:, None, None] * cx[None, :, None] * cx[None, None, :]\n    u2 = -cx[:, None, None] * sx[None, :, None] * cx[None, None, :]\n    u3 = np.zeros((n, n, n))\n    return [u1, u2, u3]\n\ndef ic_abc(n: int, a: float = 1.0, b: float = 1.0, c: float = 1.0) -> list[np.ndarray]:\n    x = grid_1d(n)\n    sx, cx = np.sin(x), np.cos(x)\n    u1 = (a * sx[None, None, :] + c * cx[None, :, None]) * np.ones((n, n, n))\n    u2 = (b * sx[:, None, None] + a * cx[None, None, :]) * np.ones((n, n, n))\n    u3 = (c * sx[None, :, None] + b * cx[:, None, None]) * np.ones((n, n, n))\n    return [u1, u2, u3]\n\ndef ic_hou_luo(n: int, gamma: float = 1.0, sigma: float = math.pi / 16,\n               perturbation: float = 0.05) -> list[np.ndarray]:\n    \"\"\"Returns VORTICITY (anti-parallel Gaussian tubes along x); convert to\n    velocity with Biot–Savart.\"\"\"\n    x = grid_1d(n)\n    inv2s2 = 1.0 / (2.0 * sigma ** 2)\n    y0, z0a, z0b = math.pi / 2, math.pi / 2, 3 * math.pi / 2\n    X = x[:, None, None]\n    Y = x[None, :, None]\n    Z = x[None, None, :]"
 },
 {
  "lang": "C99",
  "key": "c",
  "path": "nsb-lab-multilang/c/nsb_lab.c",
  "lines": 2703,
  "code": "static void ic_taylor_green(int n, double **u) {\n    double *x = malloc(sizeof(double) * n);\n    grid_1d(n, x);\n    double *sx = malloc(sizeof(double) * n), *cx = malloc(sizeof(double) * n);\n    for (int i = 0; i < n; i++) { sx[i] = sin(x[i]); cx[i] = cos(x[i]); }\n    for (int i = 0; i < n; i++)\n        for (int j = 0; j < n; j++)\n            for (int k = 0; k < n; k++) {\n                u[0][IDX3_ID(n, i, j, k)] = sx[i] * cx[j] * cx[k];\n                u[1][IDX3_ID(n, i, j, k)] = -cx[i] * sx[j] * cx[k];\n                u[2][IDX3_ID(n, i, j, k)] = 0.0;\n            }\n    free(x); free(sx); free(cx);\n}\n\nstatic void ic_abc(int n, double **u) {\n    double *x = malloc(sizeof(double) * n);\n    grid_1d(n, x);\n    double *sx = malloc(sizeof(double) * n), *cx = malloc(sizeof(double) * n);\n    for (int i = 0; i < n; i++) { sx[i] = sin(x[i]); cx[i] = cos(x[i]); }\n    for (int i = 0; i < n; i++)\n        for (int j = 0; j < n; j++)\n            for (int k = 0; k < n; k++) {\n                u[0][IDX3_ID(n, i, j, k)] = sx[k] + cx[j];\n                u[1][IDX3_ID(n, i, j, k)] = sx[i] + cx[k];\n                u[2][IDX3_ID(n, i, j, k)] = sx[j] + cx[i];"
 },
 {
  "lang": "C++17",
  "key": "cpp",
  "path": "nsb-lab-multilang/cpp/nsb_lab.cpp",
  "lines": 2181,
  "code": "static PhysField ic_taylor_green(int n) {\n    auto x = grid_1d(n);\n    PhysField u;\n    for (auto &c : u) c.assign(size_t(n) * n * n, 0.0);\n    std::vector<double> sx(n), cx(n);\n    for (int i = 0; i < n; i++) { sx[i] = std::sin(x[i]); cx[i] = std::cos(x[i]); }\n    for (int i = 0; i < n; i++)\n        for (int j = 0; j < n; j++)\n            for (int k = 0; k < n; k++) {\n                u[0][IDX(n, i, j, k)] = sx[i] * cx[j] * cx[k];\n                u[1][IDX(n, i, j, k)] = -cx[i] * sx[j] * cx[k];\n            }\n    return u;\n}\n\nstatic PhysField ic_abc(int n) {\n    auto x = grid_1d(n);\n    PhysField u;\n    for (auto &c : u) c.assign(size_t(n) * n * n, 0.0);\n    std::vector<double> sx(n), cx(n);\n    for (int i = 0; i < n; i++) { sx[i] = std::sin(x[i]); cx[i] = std::cos(x[i]); }\n    for (int i = 0; i < n; i++)\n        for (int j = 0; j < n; j++)\n            for (int k = 0; k < n; k++) {\n                u[0][IDX(n, i, j, k)] = sx[k] + cx[j];\n                u[1][IDX(n, i, j, k)] = sx[i] + cx[k];"
 },
 {
  "lang": "Rust",
  "key": "rust",
  "path": "nsb-lab-multilang/rust/src/main.rs",
  "lines": 2846,
  "code": "fn ic_taylor_green(n: usize) -> PhysField {\n    let x = grid_1d(n);\n    let mut u: PhysField = Default::default();\n    for c in u.iter_mut() {\n        *c = vec![0.0; n * n * n];\n    }\n    let sx: Vec<f64> = x.iter().map(|v| v.sin()).collect();\n    let cx: Vec<f64> = x.iter().map(|v| v.cos()).collect();\n    for i in 0..n {\n        for j in 0..n {\n            for k in 0..n {\n                u[0][idx(n, i, j, k)] = sx[i] * cx[j] * cx[k];\n                u[1][idx(n, i, j, k)] = -cx[i] * sx[j] * cx[k];\n            }\n        }\n    }\n    u\n}\n\nfn ic_abc(n: usize) -> PhysField {\n    let x = grid_1d(n);\n    let mut u: PhysField = Default::default();\n    for c in u.iter_mut() {\n        *c = vec![0.0; n * n * n];\n    }\n    let sx: Vec<f64> = x.iter().map(|v| v.sin()).collect();"
 },
 {
  "lang": "Go",
  "key": "go",
  "path": "nsb-lab-multilang/go/main.go",
  "lines": 2760,
  "code": "func icTaylorGreen(n int) PhysField {\n        x := grid1d(n)\n        var u PhysField\n        for c := range u {\n                u[c] = make([]float64, n*n*n)\n        }\n        sx := make([]float64, n)\n        cx := make([]float64, n)\n        for i := 0; i < n; i++ {\n                sx[i] = math.Sin(x[i])\n                cx[i] = math.Cos(x[i])\n        }\n        for i := 0; i < n; i++ {\n                for j := 0; j < n; j++ {\n                        for k := 0; k < n; k++ {\n                                u[0][idx3(n, i, j, k)] = sx[i] * cx[j] * cx[k]\n                                u[1][idx3(n, i, j, k)] = -cx[i] * sx[j] * cx[k]\n                        }\n                }\n        }\n        return u\n}\n\nfunc icABC(n int) PhysField {\n        x := grid1d(n)\n        var u PhysField"
 },
 {
  "lang": "PHP",
  "key": "php",
  "path": "nsb-lab-multilang/php/nsb_lab.php",
  "lines": 1682,
  "code": "function icTaylorGreenPHP(int $n): array {\n    $x = [];\n    for ($i = 0; $i < $n; $i++) $x[] = 2.0 * PI * $i / $n;\n    $n3 = $n * $n * $n;\n    $u1 = array_fill(0, $n3, 0.0);\n    $u2 = array_fill(0, $n3, 0.0);\n    for ($i = 0; $i < $n; $i++)\n        for ($j = 0; $j < $n; $j++)\n            for ($k = 0; $k < $n; $k++) {\n                $id = ($i * $n + $j) * $n + $k;\n                $u1[$id] = sin($x[$i]) * cos($x[$j]) * cos($x[$k]);\n                $u2[$id] = -cos($x[$i]) * sin($x[$j]) * cos($x[$k]);\n            }\n    return [$u1, $u2, array_fill(0, $n3, 0.0)];\n}\n\nfunction icABCPHP(int $n): array {\n    $x = [];\n    for ($i = 0; $i < $n; $i++) $x[] = 2.0 * PI * $i / $n;\n    $n3 = $n * $n * $n;\n    $u1 = array_fill(0, $n3, 0.0);\n    $u2 = array_fill(0, $n3, 0.0);\n    $u3 = array_fill(0, $n3, 0.0);\n    for ($i = 0; $i < $n; $i++)\n        for ($j = 0; $j < $n; $j++)\n            for ($k = 0; $k < $n; $k++) {"
 },
 {
  "lang": "Web",
  "key": "web",
  "path": "nsb-lab-multilang/webapp/index.html",
  "lines": 1267,
  "note": "A single self-contained HTML file: the worker carries the spectral kernels and the page carries the renderer.",
  "code": "function fft3d(p, re, im, inverse) {\n  const n = p.n, n2 = n * n;\n  const br = new Float64Array(n), bi = new Float64Array(n);\n  for (let line = 0; line < n2; line++)\n    fft1d(p, re.subarray(line*n,(line+1)*n), im.subarray(line*n,(line+1)*n), inverse);\n  for (let i = 0; i < n; i++) for (let k = 0; k < n; k++) {\n    for (let j = 0; j < n; j++) { br[j] = re[(i*n+j)*n+k]; bi[j] = im[(i*n+j)*n+k]; }\n    fft1d(p, br, bi, inverse);\n    for (let j = 0; j < n; j++) { re[(i*n+j)*n+k] = br[j]; im[(i*n+j)*n+k] = bi[j]; }\n  }\n  for (let j = 0; j < n; j++) for (let k = 0; k < n; k++) {\n    for (let i = 0; i < n; i++) { br[i] = re[(i*n+j)*n+k]; bi[i] = im[(i*n+j)*n+k]; }\n    fft1d(p, br, bi, inverse);\n    for (let i = 0; i < n; i++) { re[(i*n+j)*n+k] = br[i]; im[(i*n+j)*n+k] = bi[i]; }\n  }\n}\n\n// ───────── 2D β-plane barotropic state ─────────\nlet B2 = null;   // {n, plan, kpx, kpy, kp2, mask, nu, nu4, beta, lbox,\n                 //  what:{re,im}, uhat, vhat, t, step, series}\n\nfunction g3Rhs(G, du, uhat) {\n  const n3 = G.kx.length, n = G.n;\n  const wh = curl3d(G, uhat);\n  const u = [], w = [];\n  for (let c = 0; c < 3; c++) {\n    const uc = {re: Float64Array.from(uhat[c].re), im: Float64Array.from(uhat[c].im)};\n    fft3d(G.plan, uc.re, uc.im, true);\n    u.push(Float64Array.from(uc.re));\n    const wc = {re: Float64Array.from(wh[c].re), im: Float64Array.from(wh[c].im)};\n    fft3d(G.plan, wc.re, wc.im, true);\n    w.push(Float64Array.from(wc.re));\n  }\n  const nl = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];\n  for (let i = 0; i < n3; i++) {\n    nl[0][i] = w[1][i]*u[2][i] - w[2][i]*u[1][i];\n    nl[1][i] = w[2][i]*u[0][i] - w[0][i]*u[2][i];\n    nl[2][i] = w[0][i]*u[1][i] - w[1][i]*u[0][i];\n  }\n  const nlh = [{re:new Float64Array(n3),im:new Float64Array(n3)},\n               {re:new Float64Array(n3),im:new Float64Array(n3)},\n               {re:new Float64Array(n3),im:new Float64Array(n3)}];\n  for (let c = 0; c < 3; c++) {\n    nlh[c].re.set(nl[c]);\n    fft3d(G.plan, nlh[c].re, nlh[c].im, false);\n  }\n  project3d(G.kx, G.ky, G.kz, G.ksq, G.mask, nlh, n3);\n  for (let c = 0; c < 3; c++) {\n    const kc2 = [G.kx, G.ky, G.kz][c];\n    for (let i = 0; i < n3; i++) {\n      const damp = G.nu * G.ksq[i];\n      du[c].re[i] = nlh[c].re[i] - damp * uhat[c].re[i];\n      du[c].im[i] = nlh[c].im[i] - damp * uhat[c].im[i];\n    }\n  }\n}"
 }
];
