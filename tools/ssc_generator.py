"""Python mirror of the canonical SSC 0.2 integer generator `ssc-gen-q28-v2`.

`generate(frequency_q16, damping_q16)` reproduces `sanscript::generate` in
std/sanscript.assis bit for bit (same Q28 steps, same rounding, same loop exits),
and asserts that no intermediate leaves the signed 64-bit range. `exact()` gives the
real-valued matrix (Decimal, 60 digits) for the same quantized inputs, so tests can
measure how far the canonical integers are from correct rounding. `step()` mirrors
`Channel.step` for whole trajectories.
"""
from decimal import Decimal as D, localcontext
import math

ONE = 1 << 28
INT64 = 1 << 63
K = 921124707295  # round(2*pi/120 * 2^44)
FREQUENCY = (32768, 655360)   # 0.5 .. 10 Hz in Q16
DAMPING = (6554, 262144)      # 0.1 .. 4 in Q16


def _chk(x):
    if not -INT64 <= x < INT64:
        raise OverflowError(x)
    return x


def _mul(a, b):
    return (_chk(_chk(a * b) + (1 << 27))) >> 28


def _div(t, d):
    return (t + d // 2) // d if t >= 0 else -((-t + d // 2) // d)


def _out(v):
    return (v + 2048) >> 12 if v >= 0 else -((-v + 2048) >> 12)


def generate(frequency, damping):
    if not (FREQUENCY[0] <= frequency <= FREQUENCY[1] and DAMPING[0] <= damping <= DAMPING[1]):
        return None
    wdt = _chk(_chk(frequency * K) + 2147483648) >> 32
    zeta2 = (_chk(damping * damping) + 8) >> 4
    w2 = _mul(wdt, wdt)
    u = _mul(w2, zeta2 - ONE)
    a = (_chk(damping * wdt) + 32768) >> 16
    e = t = ONE
    n = 1
    while True:
        t = _div(_mul(t, -a), n)
        if t == 0:
            break
        e += t; n += 1
    c = t = ONE
    n = 1
    while True:
        t = _div(_mul(t, u), (2 * n - 1) * (2 * n))
        if t == 0:
            break
        c += t; n += 1
    q = t = ONE
    n = 1
    while True:
        t = _div(_mul(t, u), (2 * n) * (2 * n + 1))
        if t == 0:
            break
        q += t; n += 1
    aq = _mul(a, q); eq = _mul(e, q)
    return [_out(_mul(e, c + aq)), _out(_div(eq, 120)), _out(_chk(-_mul(w2, eq) * 120)), _out(_mul(e, c - aq))]


PI = D('3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117067982148')


def exact(frequency, damping):
    """Real matrix * 2^16 for the quantized inputs, as Decimals."""
    with localcontext() as ctx:
        ctx.prec = 60
        f = D(frequency) / 65536; z = D(damping) / 65536
        wdt = 2 * PI * f / 120; u = wdt * wdt * (z * z - 1); a = z * wdt
        e = (-a).exp(); c = D(0); q = D(0); t = D(1)
        for n in range(60):
            c += t / math.factorial(2 * n); q += t / math.factorial(2 * n + 1); t *= u
        return [v * 65536 for v in (e * (c + a * q), e * q / 120, -wdt * wdt * 120 * e * q, e * (c - a * q))]


def _p16(a, b):
    return (_chk(a * b) + 32768) >> 16


def trajectory(matrix, start, target, steps, rest=(1024, 32768)):
    """Presentation resting at `start`, retargeted to `target` before step 1 (Q16 values)."""
    m11, m12, m21, m22 = matrix
    position, velocity, calm, resting = start, 0, 0, start == target
    out = []
    for _ in range(steps):
        if not resting:
            x = position - target
            relative = _p16(m11, x) + _p16(m12, velocity)
            velocity = _p16(m21, x) + _p16(m22, velocity)
            position = target + relative
            if -rest[0] < relative < rest[0] and -rest[1] < velocity < rest[1]:
                calm += 1
            else:
                calm = 0
            if calm >= 3:
                position, velocity, calm, resting = target, 0, 0, True
        out.append((position, velocity, resting))
    return out
