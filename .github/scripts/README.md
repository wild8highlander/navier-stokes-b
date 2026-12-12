# `.github/scripts/` — Repository Verification Scripts

Small dependency-free Python 3 scripts used by the Makefile and by CI.

| Script | Called by | Purpose |
|---|---|---|
| [`verify_manifest.py`](verify_manifest.py) | `make verify-manifest`, CI job *Manifest integrity* | recomputes sha256 of every file listed in `MANIFEST.json`; exit 1 on any missing/mismatched entry |
| [`regen_manifest.py`](regen_manifest.py) | `make manifest` | rewrites `MANIFEST.json` for the current tree (metadata preserved, `date` refreshed); run only after legit content changes |
| [`check_readmes.py`](check_readmes.py) | `make check-readmes` | docs hygiene: every directory has a README and no README contains Cyrillic (English-only policy) |
| [`check_md_links.py`](check_md_links.py) | CI job *Docs links* | every relative link in a tracked Markdown file resolves to an existing file (deleted research files must not leave dangling references); inline code and fenced blocks are excluded, so operator notation like `B_theta[u](x)` is not mistaken for a link |
| [`check_action_pins.py`](check_action_pins.py) | CI job *Actions pinning audit* | every `uses:` in every workflow references a full-length commit SHA — the repository's GitHub Actions policy moves in-repo, so a tag-pinned action fails here, before a runner is even allocated |

All scripts resolve paths relative to their own location, so they work from any working
directory and on any platform (Linux, macOS, Windows, Termux).

---
Navigation: [.github](../AUTOMATION.md) · [VERIFICATION.md](../../VERIFICATION.md) · [repository root](../../README.md) · [IPL-RP-1.0](../../LICENSE.md)
