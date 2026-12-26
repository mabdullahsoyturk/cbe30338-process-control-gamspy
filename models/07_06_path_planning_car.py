"""Path planning for a car with a limited steering rate (07.06-Path-Planning-for-a-Simple-Car).

The car starts and stops at rest and ends 20 units beside its starting point. Radau
collocation with three elements of twelve points, as in the notebook; the
objective is integrated with the trapezoidal rule over all points. The problem is
nonconvex; the best local optimum of several random starts is returned.
"""

import gamspy as gp
import gamspy.math as gpm
import numpy as np
from _collocation import collocation, continuity

WHEEL_BASE, TFINAL = 2, 50
NFE, NCP = 3, 12
STEERING, STEERING_RATE = 0.5, 0.1
STARTS = 12


def solve():
    m = gp.Container()
    grid = collocation(m, NFE, NCP)
    e, j, k, a = grid.e, grid.j, grid.k, grid.a
    h = TFINAL / NFE
    # trapezoidal weights of the points in an element
    steps = h * np.diff(grid.points)
    weight = gp.Parameter(m, "weight", domain=k, records=(np.append(0, steps) + np.append(steps, 0)) / 2)

    x = gp.Variable(m, "x", type="positive", domain=[e, k])
    y = gp.Variable(m, "y", type="positive", domain=[e, k])
    theta = gp.Variable(m, "theta", domain=[e, k], description="orientation")
    v = gp.Variable(m, "v", domain=[e, k], description="speed")
    phi = gp.Variable(m, "phi", domain=[e, k], description="steering angle")
    acc = gp.Variable(m, "acc", domain=[e, k], description="acceleration")
    rate = gp.Variable(m, "rate", domain=[e, k], description="steering rate")
    states = (x, y, theta, v, phi)
    # the controls also have one value per time point, so they agree at the element boundaries
    equations = continuity(m, grid, *states, acc, rate)
    for state, rhs in {
        x: v[e, j] * gpm.cos(theta[e, j]),
        y: v[e, j] * gpm.sin(theta[e, j]),
        theta: v[e, j] * gpm.tan(phi[e, j]) / WHEEL_BASE,
        v: acc[e, j],
        phi: rate[e, j],
    }.items():
        ode = gp.Equation(m, f"ode_{state.name}", domain=[e, k])
        ode[e, j] = gp.Sum(k, a[k, j] * state[e, k]) == h * rhs
        equations.append(ode)

    phi.lo[e, k], phi.up[e, k] = -STEERING, STEERING
    rate.lo[e, k], rate.up[e, k] = -STEERING_RATE, STEERING_RATE
    for state, final in ((x, 0), (y, 20), (theta, 0), (v, 0), (phi, 0)):
        state.fx["e1", "0"] = 0
        state.fx[f"e{NFE}", str(NCP)] = final
    effort = gp.Sum([e, k], weight[k] * (0.2 * gpm.sqr(phi[e, k]) + gpm.sqr(acc[e, k]) + gpm.sqr(rate[e, k])))
    model = gp.Model(m, "car", equations=equations, problem="NLP", sense="min", objective=effort)
    best = None
    inner = ~((gp.Ord(e) == 1) & (gp.Ord(k) == 1)) & ~((gp.Ord(e) == NFE) & (gp.Ord(k) == NCP + 1))
    for _ in range(STARTS):
        for variable in (*states, acc, rate):
            variable.l[e, k].where[inner] = gpm.uniform(-0.1, 0.1)
        model.solve(solver="ipopt")
        if model.status == gp.ModelStatus.OptimalLocal and (best is None or model.objective_value < best):
            best = model.objective_value
    assert best is not None
    return {"objective": best}


if __name__ == "__main__":
    print(solve())
