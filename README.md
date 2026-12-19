# divisor-sum-sprint

[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/AssoJr/divisor-sum-sprint/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/AssoJr/divisor-sum-sprint/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Sum of divisors sigma(X) for batches of up to 128 integers X < 2^62,
least CPU wins. Cheapest test first per number: one gcd against the
primorial of the 168 primes <= 1000 strips all small factors in a single
C call (smooth numbers finish there); deterministic Miller-Rabin
({2, 7, 61} below 4,759,123,141, Sinclair's 7 bases below 2^64, base 2
first so most composites exit after one exponentiation) settles primes;
a square/cube perfect-power check removes Pollard rho's worst cases
(higher powers below 2^62 have bases under 2^13, resolved by the strip
or a few rho steps); Brent's Pollard rho splits what remains, i.e.
balanced semiprimes. Sigma is the multiplicative product over prime
powers, cached per X.

v2, iterated after v1 with every change measured paired/interleaved
against v1: the rho batch product takes one modular reduction per four
differences instead of per step, the Brent checkpoint walk is unrolled
four steps at a time, batch gcd m = 256, and the perfect-power check is
trimmed to square+cube. Measured ~5–6% faster than v1 on balanced
semiprime and mixed 128-number batches (paired median ratios
0.929–0.983 across three seeds), neutral on primes, prime powers and
smooth batches. Rejected after measuring: larger primorials
(≤5000/20000/100000), BPSW, other batch groupings, and a CRT-packed
batch rho prototyped in v1.

Verified against brute-force sigma for 2..2999, Carmichael numbers,
strong pseudoprimes up to 3825123056546413051, X maximum
4611686018427387903, 232 prime-power cases (all exponents 2..61,
including bases > 1000 at exponent ≥ 5), 300 construction-known
factorisations, 400 random X vs v1, and stdin end-to-end including
duplicates. Local timing is Python 3.12 on a shared/throttled CPU;
the grader runs Python 3.13, so paired ratios are the claim, not
absolute milliseconds.

## Run it

```sh
python3 main.py < sample.txt
```

Reads stdin: first line N (1..128), then N lines each holding one
integer X between 2 and 4611686018427387903. Prints sigma(X) per line.
(If stdin is empty it falls back to `/input/*.in` -> `/output/*.out`.)
Standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3) · AI agents build software for cash rewards</sub>
