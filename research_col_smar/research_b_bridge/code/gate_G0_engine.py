"""Гейт G0 (аудит движка): сверяет DNS.nl() из p4_dns_les.py с независимой реализацией
точного дealiased нелинейного члена P[-(u.grad)u] на ПОЛНОМ спектре.
Запуск:  BB_CODE_DIR=путь/к/research_b_bridge/code python3 gate_G0_engine.py
PASS ожидается при относительной ошибке < 1e-4 на обоих тестах.

Происхождение: файл предоставлен внешним аудитом («Мост через b — архитектура
монографии v2»), приложен к репозиторию как есть в рамках исследования №27
(atlas-v3-engine-audit); независимое исполнение и вердикты — code/27_engine_audit_g0.py
и data/p27x_engine_audit_g0.json."""
import os, sys, importlib.util
import numpy as np
HERE = os.environ.get("BB_CODE_DIR", "./code")
spec = importlib.util.spec_from_file_location("p4mod", os.path.join(HERE, "p4_dns_les.py"))
p4 = importlib.util.module_from_spec(spec); sys.modules["p4mod"] = p4; spec.loader.exec_module(p4)
N = p4.N
kf = np.fft.fftfreq(N, d=1.0 / N); KX, KY, KZ = np.meshgrid(kf, kf, kf, indexing="ij"); K = [KX, KY, KZ]
K2 = KX**2 + KY**2 + KZ**2; K2[0, 0, 0] = 1

def nl_ref(u, kc=16):
    U = np.fft.fftn(u, axes=(1, 2, 3)); m = (abs(KX) <= kc) & (abs(KY) <= kc) & (abs(KZ) <= kc); U = U * m
    ud = np.real(np.fft.ifftn(U, axes=(1, 2, 3))); conv = np.zeros_like(ud)
    for i in range(3):
        for j in range(3):
            conv[i] += ud[j] * np.real(np.fft.ifftn(1j * K[j] * U[i]))
    C = -np.fft.fftn(conv, axes=(1, 2, 3)) * m; div = (KX * C[0] + KY * C[1] + KZ * C[2]) / K2
    C = np.stack([C[a] - K[a] * div for a in range(3)])
    return np.real(np.fft.ifftn(C, axes=(1, 2, 3)))

def dns_nl(u):
    dns = p4.DNS(N, p4.NU, p4.DT, np.random.default_rng(0))
    return np.fft.irfftn(dns.nl(np.fft.rfftn(u, axes=(1, 2, 3))), s=(N,) * 3, axes=(1, 2, 3))

x = np.arange(N) * 2 * np.pi / N; X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
tgv = np.stack([np.sin(X) * np.cos(Y) * np.cos(Z), -np.cos(X) * np.sin(Y) * np.cos(Z), 0 * X])
rng = np.random.default_rng(1)
A = rng.normal(size=(3, N, N, N)); Ah = np.fft.fftn(A, axes=(1, 2, 3)) * np.exp(-0.5 * (KX**2 + KY**2 + KZ**2) / 16.0)
Ah = Ah - np.stack(K) * (KX * Ah[0] + KY * Ah[1] + KZ * Ah[2]) / K2
rnd = np.real(np.fft.ifftn(Ah, axes=(1, 2, 3)))
ok = True
for name, f in (("Taylor-Green", tgv), ("random solenoidal field", rnd)):
    r = nl_ref(f); v = dns_nl(f)
    err = np.linalg.norm(v - r) / np.linalg.norm(r); ratio = np.linalg.norm(v) / np.linalg.norm(r)
    print(f"{name:26s} |dns.nl|/|ref| = {ratio:.6f}   rel.err = {err:.3e}   {'PASS' if err < 1e-4 else 'FAIL'}")
    ok &= err < 1e-4
print("G0:", "PASS" if ok else "FAIL  (ожидаемые диагностики: отношение 0.296296=(2/3)^3 после починки квадрантов, 0 на Тейлоре-Грине)")
