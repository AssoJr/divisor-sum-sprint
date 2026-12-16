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
a perfect-power check (isqrt + prime exponents) removes prime squares,
Pollard rho's worst case; Brent's Pollard rho with batch gcd (m = 128)
splits what remains, i.e. balanced semiprimes. Sigma is the
multiplicative product over prime powers, cached per X.

A CRT-packed batch rho (all 128 walks in one big integer) was prototyped
and rejected on measurement: big-int division is quadratic, so one packed
step cost several times 128 separate small-modulus steps.

Verified against brute-force sigma for 2..2999, known sigma for primes,
prime powers and semiprimes, Carmichael numbers and the strong
pseudoprime 3825123056546413051, and constructed 128-number batches
checked against the factorisations they were built from. Local timing
(Python 3.12, shared/throttled CPU, median of 3 subprocess runs including
startup; the grader runs Python 3.13): 128 balanced semiprimes with
31-bit factors ~3.0 s, 128 primes near 2^62 ~44 ms, 128 smooth ~30 ms,
128 prime powers ~31 ms, mixed 32 of each ~0.75 s.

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
