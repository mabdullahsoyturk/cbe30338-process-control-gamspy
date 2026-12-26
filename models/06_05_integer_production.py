"""Two products in whole units (06.05-Linear-Programming-in-Pyomo, first model)."""

import gamspy as gp


def solve():
    m = gp.Container()
    a = gp.Variable(m, "a", type="integer")
    b = gp.Variable(m, "b", type="integer")
    demand = gp.Equation(m, "demand", definition=a <= 40)
    labor_a = gp.Equation(m, "labor_a", definition=a + b <= 80.5)
    labor_b = gp.Equation(m, "labor_b", definition=a + b <= 100)
    model = gp.Model(
        m, "production", equations=[demand, labor_a, labor_b], problem="MIP", sense="max", objective=40 * a + 30 * b
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": [float(a.toValue()), float(b.toValue())]}


if __name__ == "__main__":
    print(solve())
