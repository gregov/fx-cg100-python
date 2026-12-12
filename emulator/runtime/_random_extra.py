# Python versions of MicroPython 1.9.4's extra urandom functions, for unix
# builds compiled without MICROPY_PY_URANDOM_EXTRA_FUNCS. Used by random.py.

from urandom import getrandbits


def randrange(start, stop=None, step=1):
    if stop is None:
        start, stop = 0, start
    if step == 0:
        raise ValueError("step must not be 0")
    n = (stop - start + step - (1 if step > 0 else -1)) // step
    if n <= 0:
        raise ValueError("empty range for randrange()")
    return start + step * _below(n)


def randint(a, b):
    return randrange(a, b + 1)


def choice(seq):
    if not len(seq):
        raise IndexError("empty sequence")
    return seq[_below(len(seq))]


def random():
    return getrandbits(30) / 1073741824.0


def uniform(a, b):
    return a + (b - a) * random()


def _below(n):
    bits = 1
    while (1 << bits) < n:
        bits += 1
    while True:
        r = getrandbits(bits) if bits <= 32 else _big(bits)
        if r < n:
            return r


def _big(bits):
    r = 0
    while bits > 0:
        take = 30 if bits > 30 else bits
        r = (r << take) | getrandbits(take)
        bits -= take
    return r
