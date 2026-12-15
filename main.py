"""Factor up to 128 integers below 2^62 into primes, fast.

Strategy, per number:
  1. One gcd against the primorial of the primes below 1000 finds every
     distinct small prime factor at once (the gcd runs in C); those
     primes are then divided out with their full multiplicity.
  2. A deterministic Miller-Rabin test (tiered base sets, exact below
     2^64) recognises a prime remainder.
  3. Pollard's rho with Brent's cycle search and batched gcd splits a
     composite remainder; perfect squares are split by isqrt first.
Everything is deterministic: fixed polynomial constants, no clock, no
randomness, so repeated runs write identical bytes.
"""

import os
from math import cbrt, gcd, isqrt, prod

# The 168 primes below 1000.
PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
    67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137,
    139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199,
    211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277,
    281, 283, 293, 307, 311, 313, 317, 331, 337, 347, 349, 353, 359,
    367, 373, 379, 383, 389, 397, 401, 409, 419, 421, 431, 433, 439,
    443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509, 521,
    523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607,
    613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683,
    691, 701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773,
    787, 797, 809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863,
    877, 881, 883, 887, 907, 911, 919, 929, 937, 941, 947, 953, 967,
    971, 977, 983, 991, 997,
)
PRIMORIAL = prod(PRIMES)

# Deterministic Miller-Rabin base sets.  Bases 2, 7, 61 decide every
# n < 4,759,123,141; bases 2, 3, 5, 7, 11 decide every
# n < 2,152,302,898,747; the seven bases below decide every n < 2^64.
BASES_SMALL = (2, 7, 61)
BASES_MID = (2, 3, 5, 7, 11)
BASES_BIG = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Exact primality for n < 2^64 (n odd, no factor below 1000)."""
    if n < 4759123141:
        bases = BASES_SMALL
    elif n < 2152302898747:
        bases = BASES_MID
    else:
        bases = BASES_BIG
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    nm1 = n - 1
    if s == 1:
        for a in bases:
            x = pow(a, d, n)
            if x != 1 and x != nm1:
                return False
        return True
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == nm1:
                break
        else:
            return False
    return True


def rho(n):
    """A nontrivial factor of composite n, by Pollard-Brent."""
    c = 1
    while True:
        y = 2
        q = 1
        g = 1
        r = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = r - k
                if step > 128:
                    step = 128
                for _ in range(step):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += step
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def split(n, out):
    """Append the prime factors of n (no factor below 1000) to out."""
    if n == 1:
        return
    r = isqrt(n)
    if r * r == n:
        split(r, out)
        split(r, out)
        return
    r = round(cbrt(n))
    while r * r * r < n:
        r += 1
    while r * r * r > n:
        r -= 1
    if r * r * r == n:
        split(r, out)
        split(r, out)
        split(r, out)
        return
    if is_prime(n):
        out.append(n)
        return
    d = rho(n)
    split(d, out)
    split(n // d, out)


def factor(x):
    """All prime factors of x in non-decreasing order."""
    out = []
    g = gcd(x, PRIMORIAL)
    if g > 1:
        # g is the product of the distinct prime factors of x that are
        # below 1000; pull each one out of x with full multiplicity.
        for p in PRIMES:
            if p * p > g:
                break
            if g % p == 0:
                while x % p == 0:
                    x //= p
                    out.append(p)
                while g % p == 0:
                    g //= p
                if g == 1:
                    break
        if g > 1:
            # What is left of g is prime (its square exceeds g, or it
            # survived every prime below 1000 and equals a prime).
            while x % g == 0:
                x //= g
                out.append(g)
    if x > 1:
        rest = []
        split(x, rest)
        rest.sort()
        out.extend(rest)
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().split()
    numbers = [int(tok) for tok in data[1:]]
    cache = {}
    lines = []
    for x in numbers:
        got = cache.get(x)
        if got is None:
            got = " ".join(map(str, factor(x)))
            cache[x] = got
        lines.append(got)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
