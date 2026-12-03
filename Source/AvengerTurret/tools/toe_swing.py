"""Worst sideways swing of an Avenger gun (toe-in in the pitched pod frame) while the turret slews onto a far target.
Per tick: turret azimuth and pod pitch step 0.03 rad toward the target, then the gun steps its toe-in by at most r
toward the target's bearing in the pod frame (WeaponLookAt). Returns the worst |toe-in| and the worst time, after
the turret arrives, that a gun is still more than 0.5 degrees off."""
import math

STEP = 0.03


def toward(cur, want, step):
    return cur + max(-step, min(step, want - cur))


def run(r, p0, phi0, el):
    a, p, g = 0.0, math.radians(p0), 0.0
    phi, e = math.radians(phi0), math.radians(el)
    worst, arrived, off_after = 0.0, None, 0
    for tick in range(600):
        a = toward(a, phi, STEP)
        p = toward(p, e, STEP)
        rel = phi - a
        t = (math.cos(e) * math.sin(rel), math.cos(e) * math.cos(rel), math.sin(e))
        f = (0.0, math.cos(p), math.sin(p))
        want = math.atan2(t[0], t[1] * f[1] + t[2] * f[2])
        g = toward(g, want, r)
        worst = max(worst, abs(g))
        if arrived is None and abs(rel) < 1e-9 and abs(p - e) < 1e-9:
            arrived = tick
        if arrived is not None and abs(want - g) > math.radians(0.5):
            off_after = tick - arrived + 1
    return math.degrees(worst), off_after / 60.0


for r in (0.0015, 0.0025, 0.003, 0.0035, 0.008):
    w, rec = 0.0, 0.0
    for p0 in (-15, 0, 30, 60, 80):
        for phi in range(-180, 181, 10):
            for el in (-15, 0, 30, 60, 80):
                s, t = run(r, p0, phi, el)
                w, rec = max(w, s), max(rec, t)
    print("rate %.4f rad/tick (%.1f deg/s): worst toe-in %.1f deg, worst time off target after arrival %.2f s"
          % (r, math.degrees(r) * 60, w, rec))
