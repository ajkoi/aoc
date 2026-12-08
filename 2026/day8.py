# Seed: nrjgmfpv
# Password start: 1492
# Password length: 16
#
#

from math import isqrt


def p1(inp, s, l):
    n = 0
    while len(inp) < s + l:
        sub = inp[n : n + n + 1]
        inp = inp + sub[::-1]
        print(inp)
        n += 1
    return inp[s - 1 : s + l - 1]


def letter(seed, p):
    s = len(seed)
    while p > s:
        m = p - s
        n = (isqrt(8 * m + 1) - 1) // 2
        if n * (n + 1) // 2 < m:
            n += 1
        before = s + n * (n - 1) // 2
        k = p - before
        p = 2 * n - k
    return seed[p - 1]


def p2(inp, s, l):
    return "".join(letter(inp, p) for p in range(s, s + l))
