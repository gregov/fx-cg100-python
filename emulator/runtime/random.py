# random for the GRAPH MATH+ emulator.
#
# The calculator runs MicroPython 1.9.4, whose random module has these
# functions: getrandbits, seed, randrange, randint, choice, random, uniform.
# Builds of the unix port without them (the macOS build) get Python versions
# with the same behaviour. shuffle, sample and the other CPython functions
# are deliberately missing, as on the calculator.

from urandom import *

try:
    randrange
except NameError:
    from _random_extra import randrange, randint, choice, random, uniform
