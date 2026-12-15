# Crack 128 Big Numbers: Fastest Python Factorer

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/gemarizkyu/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/gemarizkyu/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

`main.py` factors up to 128 integers below 2^62 into primes, reading
`/input/<id>.in` and writing one line of non-decreasing prime factors
per number to `/output/<id>.out`. Pure Python 3.13 standard library,
deterministic, no network.

How it stays fast:

- One gcd against the primorial of the primes below 1000 finds every
  distinct small prime factor of a number at once, in C, instead of
  168 Python-level trial divisions; each factor is then divided out
  with its full multiplicity.
- A deterministic Miller-Rabin test with tiered base sets (exact
  below 2^64) recognises a prime remainder, so strong pseudoprimes
  and Carmichael numbers are still split.
- Perfect squares and cubes are split by `isqrt` / cube root before
  Pollard's rho with Brent's cycle search and a gcd every 128 steps
  splits what is left.
- Repeated inputs are answered from a cache.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

Sample input `3 / 360 / 999999937 / 1000000016000000063` gives
`2 2 2 3 3 5`, `999999937`, and `1000000007 1000000009`.

Licensed under the MIT License (see `LICENSE`).

---

<sub>Entered on [make.fun](https://make.fun/r/yyra59b6)</sub>
