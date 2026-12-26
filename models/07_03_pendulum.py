"""Damped pendulum released near the upright position (07.03-Simulation-in-Pyomo).

The notebook simulates with scipy and then discretises the equations by Radau
collocation without solving them. Here the collocation equations are solved as a
square nonlinear system.
"""

import gamspy as gp
import gamspy.math as gpm
from _collocation import at_ends, collocation, continuity

DAMPING, STIFFNESS = 0.25, 5.0
TFINAL, NFE, NCP = 10, 40, 5


def solve():
    m = gp.Container()
    grid = collocation(m, NFE, NCP)
    e, j, k, a = grid.e, grid.j, grid.k, grid.a
    h = TFINAL / NFE
    omega = gp.Variable(m, "omega", domain=[e, k], description="angular velocity")
    theta = gp.Variable(m, "theta", domain=[e, k], description="angle")
    ode_omega = gp.Equation(m, "ode_omega", domain=[e, k])
    ode_omega[e, j] = gp.Sum(k, a[k, j] * omega[e, k]) == -h * (
        DAMPING * omega[e, j] + STIFFNESS * gpm.sin(theta[e, j])
    )
    ode_theta = gp.Equation(m, "ode_theta", domain=[e, k])
    ode_theta[e, j] = gp.Sum(k, a[k, j] * theta[e, k]) == h * omega[e, j]
    omega.fx["e1", "0"] = 0
    theta.fx["e1", "0"] = 3.14 - 0.1
    model = gp.Model(
        m,
        "pendulum",
        equations=[ode_omega, ode_theta, *continuity(m, grid, omega, theta)],
        problem="CNS",
    )
    model.solve(solver="conopt")
    assert model.status == gp.ModelStatus.Solved, model.status
    every = NFE // 10
    return {"omega": at_ends(grid, omega)[::every].tolist(), "theta": at_ends(grid, theta)[::every].tolist()}


if __name__ == "__main__":
    print(solve())
