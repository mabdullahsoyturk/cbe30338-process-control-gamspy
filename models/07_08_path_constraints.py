"""Optimal control with an inequality on the state path (07.08-Path-Constraints).

Radau collocation with three elements of twelve points, as in the notebook, which
writes the same problem in three ways.
"""

import gamspy as gp
import gamspy.math as gpm
from _collocation import collocation, continuity

NFE, NCP = 3, 12


def solve():
    m = gp.Container()
    grid = collocation(m, NFE, NCP)
    e, j, k, a = grid.e, grid.j, grid.k, grid.a
    x1, x2, x3 = (gp.Variable(m, name, domain=[e, k]) for name in ("x1", "x2", "x3"))
    u = gp.Variable(m, "u", domain=[e, k], description="control")
    equations = continuity(m, grid, x1, x2, x3)
    for state, rhs in {
        x1: x2[e, j],
        x2: u[e, j] - x2[e, j],
        x3: gpm.sqr(x1[e, j]) + gpm.sqr(x2[e, j]) + 0.005 * gpm.sqr(u[e, j]),
    }.items():
        ode = gp.Equation(m, f"ode_{state.name}", domain=[e, k])
        ode[e, j] = NFE * gp.Sum(k, a[k, j] * state[e, k]) == rhs
        equations.append(ode)
    x2.up[e, k] = 8 * gpm.sqr(grid.time[e, k] / NFE - 0.5) - 0.5
    x1.fx["e1", "0"], x2.fx["e1", "0"], x3.fx["e1", "0"] = 0, -1, 0
    model = gp.Model(m, "path", equations=equations, problem="NLP", sense="min", objective=1 * x3[f"e{NFE}", str(NCP)])
    model.solve(solver="conopt")
    assert model.status == gp.ModelStatus.OptimalLocal
    return {"objective": model.objective_value, "x1_final": x1.toDense()[-1, -1].item()}


if __name__ == "__main__":
    print(solve())
