"""Crude oil purchases of a refinery (06.03-Linear-Programming; also in 06.99-Pyomo-Examples).

The second result has a kerosene limit of 2001 instead of 2000 barrels per day, as
in the notebook; the marginal value of the limit is returned as well.
"""

import gamspy as gp

PRODUCTS = {  # sales price, largest production [barrels/day]
    "gasoline": (72, 24000),
    "kerosene": (48, 2000),
    "fuel_oil": (42, 6000),
    "residual": (20, 100000),
}
CRUDES = {"crude_1": (48, 1.0), "crude_2": (30, 2.0)}  # price, processing cost
YIELDS = {
    "gasoline": {"crude_1": 0.80, "crude_2": 0.44},
    "kerosene": {"crude_1": 0.05, "crude_2": 0.10},
    "fuel_oil": {"crude_1": 0.10, "crude_2": 0.36},
    "residual": {"crude_1": 0.05, "crude_2": 0.10},
}


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=list(PRODUCTS), description="products")
    c = gp.Set(m, "c", records=list(CRUDES), description="crude oils")
    price = gp.Parameter(m, "price", domain=p, records=[(k, v[0]) for k, v in PRODUCTS.items()])
    limit = gp.Parameter(m, "limit", domain=p, records=[(k, v[1]) for k, v in PRODUCTS.items()])
    cost = gp.Parameter(m, "cost", domain=c, records=[(k, sum(v)) for k, v in CRUDES.items()])
    share = gp.Parameter(
        m, "share", domain=[p, c], records=[(i, j, v) for i, r in YIELDS.items() for j, v in r.items()]
    )
    x = gp.Variable(m, "x", type="positive", domain=c, description="crude processed")
    y = gp.Variable(m, "y", type="positive", domain=p, description="product made")
    refine = gp.Equation(m, "refine", domain=p)
    refine[p] = y[p] == gp.Sum(c, share[p, c] * x[c])
    market = gp.Equation(m, "market", domain=p)
    market[p] = y[p] <= limit[p]
    model = gp.Model(
        m,
        "refinery",
        equations=[refine, market],
        problem="LP",
        sense="max",
        objective=gp.Sum(p, price[p] * y[p]) - gp.Sum(c, cost[c] * x[c]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    results = {
        "objective": model.objective_value,
        "crude": x.toDict(),
        "value_of_kerosene_limit": market.records.set_index("p")["marginal"]["kerosene"].item(),
    }
    limit["kerosene"] = 2001
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return results | {
        "objective_2001": model.objective_value,
        "crude_2001": x.toDict(),
        "products_2001": y.toDict(),
    }


if __name__ == "__main__":
    print(solve())
