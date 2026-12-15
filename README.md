# Dual_EC_DRBG: Backdoor Reproduction and Verifiable-Parameter Mitigation

Reproducible study of the Dual_EC_DRBG kleptographic backdoor on NIST P-256,
built for **IF4020 Kriptografi (ITB), 2026/2027**. All parameters are
self-generated in a sandbox; the repository exists to show *why* unexplained
elliptic-curve constants are dangerous and *how* to generate them so a trapdoor
cannot exist. The defensive mitigation is the central contribution.

> ⚠️ Educational use only. There is no real key, system, or victim anywhere in
> this code. Do not point it at anything you do not own.

## What it does

| Stage | Result |
|-------|--------|
| Implement Dual_EC_DRBG from EC arithmetic up | pure-Python, auditable |
| Install trapdoor `Q = [d]P` and recover state | full state from **2** output blocks, predicts all later output |
| Cost vs. truncated bits `b` | follows `2^(b-1)`, trivial at the standard `b = 16` |
| Output needed | 1 block + 16 bits of the next → unique state |
| **Mitigation:** verifiable hash-to-curve `Q` | no known `d`; residual attack = ECDLP ≈ **2^128** |
| Throughput vs. HMAC-/CTR-DRBG | Dual_EC is ~1800× slower than HMAC-DRBG |

## Layout

```
src/            core library
  ec.py           prime-field + elliptic-curve arithmetic (Jacobian scalar mult)
  p256.py         NIST P-256 parameters
  dualec.py       Dual_EC_DRBG generator
  attack.py       trapdoor state-recovery
  verifiable_q.py nothing-up-my-sleeve hash-to-curve derivation of Q (mitigation)
  safe_drbg.py    HMAC-DRBG and CTR-DRBG baselines
  toy_ecdlp.py    small prime-order curves + baby-step giant-step
experiments/    exp1..exp5 + make_figures.py
results/        data/ (CSV), figures/ (PDF+PNG), screenshots/ (console PNGs)
paper/          IEEE LaTeX source (main.tex, refs.bib) and compiled main.pdf
```

## Reproduce

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cd experiments
python exp1_recovery.py      # end-to-end recovery + prediction
python exp2_truncation.py    # work vs. truncated bits
python exp3_candidates.py    # output needed to isolate the state
python exp4_mitigation.py    # verifiable Q + ECDLP extrapolation
python exp5_benchmark.py     # DRBG throughput
python make_figures.py       # build figures from the CSVs
```

Build the paper:

```bash
cd paper
latexmk -pdf main.tex        # or: pdflatex main && bibtex main && pdflatex main x2
```

## The attack in one equation

With `Q = [d]P` the output point factors as
`R_i = [s_i]Q = [d]([s_i]P) = [d]A_i`, so a holder of `d` computes
`A_i = [d^-1]R_i` and reads the next state `s_{i+1} = x(A_i)` directly from one
(partially truncated) output block. Remove the known `d` — by deriving `Q` from
a public hash — and this shortcut disappears, leaving only the `√n`-hard ECDLP.

## References

Shumow & Ferguson (CRYPTO 2007 rump); Brown & Gjøsteen (CRYPTO 2007);
Bernstein, Lange & Niederhagen, *Dual EC: A Standardized Back Door* (2016);
Checkoway et al., *A Systematic Analysis of the Juniper Dual EC Incident*
(CCS 2016); NIST SP 800-90A Rev. 1. Full list in `paper/refs.bib`.

## License

MIT — see [LICENSE](LICENSE).
