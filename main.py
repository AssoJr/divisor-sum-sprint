"""Divisor Sum Sprint: sigma(X) for up to 128 integers X < 2^62.

Pipeline per X, cheapest first:
  1. One gcd against the primorial of all primes <= 1000 (a single C call)
     strips every small prime factor; smooth numbers finish here.
  2. Deterministic Miller-Rabin: bases {2, 7, 61} below 4,759,123,141,
     Sinclair's 7 bases {2, 325, 9375, 28178, 450775, 9780504, 1795265022}
     below 2^64.  Base 2 runs first, so most composites exit after one
     modular exponentiation and primes cost only the full set.
  3. Perfect-power check, square and cube only: a prime square near 2^62
     would otherwise be Pollard rho's worst case, and a prime cube's root
     is near 2^21.  Every other perfect power below 2^62 has a base below
     2^13, which rho (or the primorial strip) resolves in a few steps.
  4. Brent's Pollard rho with batch gcd (m = 256) for what is left --
     balanced semiprimes and the like.  The batch product takes one
     modular reduction per four differences instead of per step, and the
     checkpoint walk is unrolled four steps at a time; both measured
     faster head-to-head against the plain loop.
Sigma is then the multiplicative product over prime powers.  Results are
cached, so repeated X in a batch are free.  Standard library only.
"""

import sys
from math import gcd, isqrt

_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139,
    149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223,
    227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293,
    307, 311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383,
    389, 397, 401, 409, 419, 421, 431, 433, 439, 443, 449, 457, 461,
    463, 467, 479, 487, 491, 499, 503, 509, 521, 523, 541, 547, 557, 563,
    569, 571, 577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643,
    647, 653, 659, 661, 673, 677, 683, 691, 701, 709, 719, 727, 733, 739,
    743, 751, 757, 761, 769, 773, 787, 797, 809, 811, 821, 823, 827, 829,
    839, 853, 857, 859, 863, 877, 881, 883, 887, 907, 911, 919, 929, 937,
    941, 947, 953, 967, 971, 977, 983, 991, 997,
)
_PRIMORIAL = 1
for _p in _PRIMES:
    _PRIMORIAL *= _p


def _is_prime(n):
    """Deterministic Miller-Rabin for n < 2^64 (n odd, no factor <= 1000,
    or small enough that the base tiers still decide it exactly)."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _perfect_power(n):
    """Return (root, exponent) if n is a square or a cube, else None.

    Higher odd powers need no check: below 2^62 their base is under
    2^(62/5) < 5400, so the primorial strip or a few rho steps find it.
    Even exponents are squares; exponents divisible by 3 are cubes.
    """
    r = isqrt(n)
    if r * r == n:
        return r, 2
    r = int(round(n ** (1.0 / 3)))
    for cand in (r - 2, r - 1, r, r + 1, r + 2):
        if cand > 1 and cand * cand * cand == n:
            return cand, 3
    return None


def _rho(n):
    """One nontrivial factor of composite n via Brent's Pollard rho."""
    c = 1
    while True:
        y = 2
        q = 1
        g = 1
        r = 1
        ys = y
        x = y
        while g == 1:
            x = y
            full = r & ~3
            for _ in range(0, full, 4):
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
            for _ in range(r - full):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > 256:
                    lim = 256
                full = lim & ~3
                for _ in range(0, full, 4):
                    y = (y * y + c) % n
                    d = x - y
                    y = (y * y + c) % n
                    d *= x - y
                    y = (y * y + c) % n
                    d *= x - y
                    y = (y * y + c) % n
                    d *= x - y
                    q = q * d % n
                for _ in range(lim - full):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 256
            r <<= 1
        if g == n:
            # Batch caught both factors at once: replay the last batch
            # step by step to isolate one of them.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1  # unlucky polynomial for this n; retry with the next one


def _factor_into(n, factors, mult=1, known_composite=False):
    """Merge the prime factorisation of n into dict `factors`,
    counting each prime `mult` times (for perfect powers)."""
    if n == 1:
        return
    if not known_composite and _is_prime(n):
        factors[n] = factors.get(n, 0) + mult
        return
    power = _perfect_power(n)
    if power is not None:
        root, e = power
        _factor_into(root, factors, mult * e)
        return
    d = _rho(n)
    _factor_into(d, factors, mult)
    _factor_into(n // d, factors, mult)


_cache = {}


def sigma(x):
    """Sum of all positive divisors of x (2 <= x < 2^62)."""
    hit = _cache.get(x)
    if hit is not None:
        return hit
    factors = {}
    m = x
    g = gcd(m, _PRIMORIAL)
    if g > 1:
        for p in _PRIMES:
            if g == 1:
                break
            if p * p > g:
                # What is left of g is itself prime.
                p = g
                g = 1
            elif g % p:
                continue
            else:
                g //= p
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            if e:
                factors[p] = e
    if m > 1:
        if _is_prime(m):
            if not factors:
                result = x + 1
                _cache[x] = result
                return result
            factors[m] = 1
        else:
            _factor_into(m, factors, known_composite=True)
    result = 1
    for p, e in factors.items():
        if e == 1:
            result *= p + 1
        else:
            result *= (pow(p, e + 1) - 1) // (p - 1)
    _cache[x] = result
    return result


def _solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    if len(nums) > 1 and 1 <= nums[0] <= 128 and len(nums) - 1 >= nums[0]:
        xs = nums[1:1 + nums[0]]
    else:
        xs = nums
    return ("\n".join(str(sigma(x)) for x in xs) + "\n").encode()


def main():
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.buffer.write(_solve(data))
        return
    # Fallback for file-based harnesses: only reached when stdin is empty,
    # so the stdin path above pays nothing for it.
    import os
    try:
        names = sorted(os.listdir("/input"))
    except OSError:
        return
    os.makedirs("/output", exist_ok=True)
    for name in names:
        if not name.endswith(".in"):
            continue
        with open(os.path.join("/input", name), "rb") as fh:
            out = _solve(fh.read())
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as fh:
            fh.write(out)


if __name__ == "__main__":
    main()
