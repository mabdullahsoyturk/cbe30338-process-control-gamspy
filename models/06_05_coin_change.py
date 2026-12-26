"""Fewest coins for an amount (06.05-Linear-Programming-in-Pyomo; the second amount is in 06.99-Pyomo-Examples)."""

import gamspy as gp

COINS = {"penny": 1, "nickel": 5, "dime": 10, "quarter": 25, "half-dollar": 50}


def make_change(amount, coins):
    m = gp.Container()
    c = gp.Set(m, "c", records=list(coins))
    worth = gp.Parameter(m, "worth", domain=c, records=list(coins.items()))
    x = gp.Variable(m, "x", type="integer", domain=c, description="number of coins")
    total = gp.Equation(m, "total", definition=gp.Sum(c, worth[c] * x[c]) == amount)
    model = gp.Model(m, "change", equations=[total], problem="MIP", sense="min", objective=gp.Sum(c, x[c]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return x.toDict()


def solve():
    without_half = {name: worth for name, worth in COINS.items() if name != "half-dollar"}
    return {"cents_83": make_change(83, COINS), "cents_1034": make_change(1034, without_half)}


if __name__ == "__main__":
    print(solve())
