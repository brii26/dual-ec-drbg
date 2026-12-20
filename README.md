# Dual_EC_DRBG: Backdoor Reproduction and Verifiable-Parameter Mitigation

Reproducible study of the Dual_EC_DRBG kleptographic backdoor on NIST P-256, built for IF4020 Kriptografi (ITB), 2026/2027. All parameters are generated locally in a sandbox. The repository shows why unexplained elliptic-curve constants are dangerous and how to generate them so a trapdoor cannot exist. The mitigation is the central contribution.

> Educational use only. There is no real key, system, or victim anywhere in this code. Do not point it at anything you do not own.

The compiled paper is [`docs/Makalah_Dual_EC_DRBG_Brian_Ricardo_Tamin.pdf`](docs/Makalah_Dual_EC_DRBG_Brian_Ricardo_Tamin.pdf).

## Video

Video presentation (YouTube): https://youtu.be/1Q3gVZE5Vh0

## Results at a glance

| Question | Result |
|----------|--------|
| Can the state be recovered with the trapdoor? | Yes, from 2 output blocks; the next 10 blocks were predicted 10 out of 10 |
| Attack cost versus truncated bits b | About 2^(b-1) candidates, measured; trivial at the standard b = 16 |
| Output needed to fix the state | 1 block plus 16 bits of the next block |
| Does verifiable Q remove the trapdoor? | Yes; the remaining attack is the ECDLP, about 2^128 operations |
| Cost of Dual_EC itself | About 1800 times slower than HMAC-DRBG |

## How the case is built

```mermaid
flowchart TD
  A["Implement P-256 arithmetic and Dual_EC_DRBG"] --> B["Pick own secret scalar d and set Q = d*P"]
  B --> C["Run generator, observe truncated output blocks"]
  C --> D["Trapdoor recovery: enumerate missing bits, invert with d"]
  D --> E["Verify: recovered state predicts later blocks"]
  E --> F["Measure cost versus truncation and observed output"]
  F --> G["Mitigation: derive Q from a public hash, no known d"]
  G --> H["Show recovery fails, measure residual ECDLP cost"]
  H --> I["Compare speed with HMAC-DRBG and CTR-DRBG"]
```

Everything is self-generated: the trapdoor d, the seeds, and the derivation seed of the verifiable Q are constants in the experiment scripts. Each script writes raw numbers to CSV in `results/data/` before any figure is drawn.

## Mechanism and formulas

Curve: y^2 = x^3 + a*x + b (mod p), group order n. Notation: x(T) is the x-coordinate of point T, [k]T is scalar multiplication, s_i is the internal state, b is the number of truncated high bits, and l = 256 - b.

Generator (code: `src/dualec.py`):

```
s_i = x([s_(i-1)] P)        state update through P
r_i = x([s_i] Q)            output point through Q
o_i = r_i mod 2^l           keep the low l bits (b = 16 gives 240 bits per block)
```

```mermaid
flowchart LR
  S0["state s_(i-1)"] -->|"multiply by P, take x"| S1["state s_i"]
  S1 -->|"multiply by Q, take x"| R["x-coordinate r_i"]
  R -->|"drop top b bits"| O["output o_i"]
  S1 -.->|"next block"| S0
```

Trapdoor (the relation between P and Q). If Q = [d]P for a secret d:

```
R_i = [s_i]Q = [s_i][d]P = [d]([s_i]P) = [d]A_i,   where A_i = [s_i]P
x(A_i) = s_(i+1)           by the state update
A_i = [d^-1]R_i  (mod n)   so the holder of d gets the next state from the output point
```

Recovery (code: `src/attack.py`). The top b bits of r_1 were dropped, so enumerate them:

```
for h in 0 .. 2^b - 1:
    r_hat = h * 2^l + o_1                  glue the guess onto the observed low bits
    R_hat = lift_x(r_hat)                  skip if r_hat is not a valid x-coordinate
    A_hat = [d^-1] R_hat
    s_hat = x(A_hat)                       candidate next state
    accept if x([s_hat]Q) mod 2^l == o_2   confirm against the next block
```

```mermaid
flowchart TD
  A["Observed blocks o1, o2 and trapdoor d"] --> B["For each guess h of the missing top bits"]
  B --> C["Form r_hat from h and o1"]
  C --> D{"Valid x-coordinate on the curve?"}
  D -->|"no"| B
  D -->|"yes"| E["A_hat = d inverse times R_hat, s_hat = x(A_hat)"]
  E --> F{"x(s_hat times Q) low bits equal o2?"}
  F -->|"no"| B
  F -->|"yes"| G["State recovered, predict all later blocks"]
```

Cost model, confirmed by the experiments:

```
expected candidates tried        = 2^(b-1)       true value is uniform in [0, 2^b)
valid x-coordinates              = about half of the guesses
false match per candidate        = 2^(-l)        so the first match is the true state
candidate states after block 1   = about 2^(b-1) valid lifts (8216 at b = 14)
each revealed bit of next block  = halves the survivors (8216, then 36 at 8 bits, then 1 at 16 bits)
```

## Mitigation: verifiable Q

The attack needs a known d with Q = [d]P. Derive Q from a public seed by try-and-increment hash-to-curve (code: `src/verifiable_q.py`):

```
for c = 0, 1, 2, ...:
    x = SHA-256(seed concatenated with c as 4 bytes) mod p
    Q = first x with a valid point on the curve (even y)
```

```mermaid
flowchart TD
  A["Public seed string"] --> B["x = SHA-256 of seed and counter, mod p"]
  B --> C{"x lifts to a curve point?"}
  C -->|"no"| D["counter = counter + 1"]
  D --> B
  C -->|"yes"| E["Q = that point"]
  E --> F["Anyone can recompute Q and audit it"]
  E --> G["No d with Q = d*P is known, trapdoor path is closed"]
```

With the published seed the derivation succeeds at counter 1. Running the same recovery with a guessed d fails (`experiments/exp4_mitigation.py`). The only remaining route is to solve the ECDLP for d. Cost is measured with baby-step giant-step on small prime-order curves (code: `src/toy_ecdlp.py`):

```
m = ceil(sqrt(n)); baby table {[j]P : 0 <= j < m}; giant steps from Q by -[m]P
steps = c * sqrt(n)          fitted c = 1.308 over group orders 1033 to 299603
P-256 estimate = c * sqrt(n) = about 4.45e38 = 2^128.4 operations (infeasible)
```

Verifiable Q does not make Dual_EC a good generator: it stays slow and its output keeps a known bias. In practice use HMAC-DRBG or CTR-DRBG (`src/safe_drbg.py`), which update state through one-way symmetric primitives and have no algebraic trapdoor.

## Where the numbers and ideas come from

| Item | Source |
|------|--------|
| Dual_EC_DRBG design and the Q = d*P trapdoor | Shumow and Ferguson, CRYPTO 2007 rump session: https://rump2007.cr.yp.to/15-shumow.pdf |
| Output bias and security analysis | Brown and Gjosteen, CRYPTO 2007: https://eprint.iacr.org/2007/048 |
| Full treatment of the back door and truncated-output attack | Bernstein, Lange and Niederhagen: https://eprint.iacr.org/2015/767 |
| Deployed case (Juniper ScreenOS) | Checkoway et al., CCS 2016: https://eprint.iacr.org/2016/376 |
| DRBG standard and the symmetric alternatives | NIST SP 800-90A Rev. 1: https://csrc.nist.gov/pubs/sp/800/90/a/r1/final |
| Baby-step giant-step and the sqrt(n) bound | Handbook of Applied Cryptography, chapter 3: https://cacr.uwaterloo.ca/hac/ |
| Hash-to-curve idea (the code uses the simple try-and-increment variant) | RFC 9380: https://www.rfc-editor.org/rfc/rfc9380 |
| Curve choice and ECDLP security level | SafeCurves: https://safecurves.cr.yp.to/ |

The 2^(b-1) cost, the survivor counts, the fitted constant c and the throughput figures are measured by the experiment scripts, not taken from a reference. All sources were accessed on 2026-12-20.

## Experiments

| Script | Measures | Output |
|--------|----------|--------|
| `experiments/exp1_recovery.py` | End-to-end recovery and prediction at b = 16 | `results/data/exp1_recovery.csv`, screenshot |
| `experiments/exp2_truncation.py` | Candidates and time for b = 8, 10, 12, 14, 16 (5 seeds) | `results/data/exp2_truncation.csv` |
| `experiments/exp3_candidates.py` | Surviving candidate states as next-block bits are revealed | `results/data/exp3_candidates.csv` |
| `experiments/exp4_mitigation.py` | Verifiable Q, failed recovery, BSGS cost and extrapolation | `results/data/exp4_*.csv`, screenshot |
| `experiments/exp5_benchmark.py` | Throughput of Dual_EC, HMAC-DRBG, CTR-DRBG | `results/data/exp5_benchmark.csv` |
| `experiments/make_figures.py` | Builds the figures from the CSV files | `results/figures/` |

Measured on one workstation (AMD Ryzen 7 7730U, Python 3.14). Timings depend on the machine; the candidate counts and scaling do not.

## Layout

```
src/
  ec.py             field and elliptic-curve arithmetic (Jacobian scalar multiplication, lift_x)
  p256.py           NIST P-256 parameters
  dualec.py         Dual_EC_DRBG generator
  attack.py         trapdoor state recovery
  verifiable_q.py   hash-to-curve derivation of Q (mitigation)
  safe_drbg.py      HMAC-DRBG and CTR-DRBG baselines
  toy_ecdlp.py      small prime-order curves and baby-step giant-step
experiments/        exp1 to exp5 and make_figures.py
results/            data (CSV), figures, console screenshots
docs/               compiled paper (PDF)
```

## Reproduce

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cd experiments
python exp1_recovery.py
python exp2_truncation.py
python exp3_candidates.py
python exp4_mitigation.py
python exp5_benchmark.py
python make_figures.py
```

Experiments 1 and 2 take minutes because the curve arithmetic is pure Python.

## License

MIT, see [LICENSE](LICENSE).
