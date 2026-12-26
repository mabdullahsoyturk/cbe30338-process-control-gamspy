"""Infusion of an antibiotic (07.01-Simulation-and-Optimal-Control-in-Pharmacokinetics).

One-compartment model with backward differences (200 intervals) and the
trapezoidal rule. First the concentration follows a setpoint; then only
concentrations below a target are penalised and there is an upper limit. The
simulation with a constant rate uses the same equation with a fixed rate.
"""

import gamspy as gp
import gamspy.math as gpm

HOURS, NT = 72, 200
VOLUME, CLEARANCE = 5.0, 0.625  # litres, litres/hour
U_MAX = 50  # mg/hour
SETPOINT, TARGET, LARGEST = 25, 20, 25  # mg/litre


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(NT + 1), description="time points")
    dt = HOURS / NT
    weight = gp.Parameter(
        m, "weight", domain=t, records=[(n, dt * (0.5 if n in (0, NT) else 1)) for n in range(NT + 1)]
    )
    u = gp.Variable(m, "u", type="positive", domain=t, description="infusion rate")
    c = gp.Variable(m, "c", type="positive", domain=t, description="concentration")
    short = gp.Variable(m, "short", type="positive", domain=t, description="shortfall below the target")
    ode = gp.Equation(m, "ode", domain=t)
    ode[t].where[gp.Ord(t) > 1] = VOLUME * (c[t] - c[t.lag(1)]) == dt * (u[t] - CLEARANCE * c[t])
    shortfall = gp.Equation(m, "shortfall", domain=t)
    shortfall[t] = short[t] >= TARGET - c[t]

    tracking = gp.Model(
        m,
        "tracking",
        equations=[ode],
        problem="QCP",
        sense="min",
        objective=gp.Sum(t, weight[t] * gpm.sqr(c[t] - SETPOINT)),
    )
    above = gp.Model(
        m,
        "above",
        equations=[ode, shortfall],
        problem="QCP",
        sense="min",
        objective=gp.Sum(t, weight[t] * gpm.sqr(short[t])),
    )

    u.fx[t] = SETPOINT * CLEARANCE
    c.fx["0"] = 0
    constant = gp.Model(m, "constant", equations=[ode], problem="LP", sense=gp.Sense.FEASIBILITY)
    constant.solve()
    assert constant.status == gp.ModelStatus.OptimalGlobal
    simulated = c.toDense()
    results = {"constant_rate": simulated[::50].tolist()}

    u.lo[t], u.up[t] = 0, U_MAX
    tracking.solve(solver="cplex")
    assert tracking.status == gp.ModelStatus.OptimalGlobal
    results["setpoint"] = tracking.objective_value
    results["setpoint_c"] = c.toDense()[::10].tolist()

    c.up[t] = LARGEST
    c.fx["0"] = 0
    above.solve(solver="cplex")
    assert above.status == gp.ModelStatus.OptimalGlobal
    results["target"] = above.objective_value
    return results


if __name__ == "__main__":
    print(solve())
