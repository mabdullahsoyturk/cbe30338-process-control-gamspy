"""First-order system with a step input after five time units (07.05-First-Order-System-in-Pyomo).

Backward differences with 50 intervals, as in the notebook.
"""

import gamspy as gp

TFINAL, NT, TAU, GAIN = 10, 50, 1, 5


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(NT + 1), description="time points")
    dt = TFINAL / NT
    u = gp.Parameter(m, "u", domain=t, records=[(n, 1) for n in range(NT + 1) if n * TFINAL >= 5 * NT])
    y = gp.Variable(m, "y", domain=t)
    ode = gp.Equation(m, "ode", domain=t)
    ode[t].where[gp.Ord(t) > 1] = TAU * (y[t] - y[t.lag(1)]) + dt * y[t] == dt * GAIN * u[t]
    y.fx["0"] = 0
    model = gp.Model(m, "first_order", equations=[ode], problem="LP", sense=gp.Sense.FEASIBILITY)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"y": y.toDense()[::5].tolist()}


if __name__ == "__main__":
    print(solve())
