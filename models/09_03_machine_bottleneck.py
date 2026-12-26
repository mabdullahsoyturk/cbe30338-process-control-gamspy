"""Seven jobs on one, two and three machines with big-M constraints (09.03-Machine-Bottleneck).

One machine: smallest total time past due. Several machines: total time past due
plus makespan minus total earliness.
"""

import gamspy as gp
from _jobs import HORIZON, job_data


def schedule(machines, big_m, shorten):
    m = gp.Container()
    j, k, pairs, release, duration, due = job_data(m)
    i = gp.Set(m, "i", records=machines, description="machines")
    start = gp.Variable(m, "start", type="positive", domain=j)
    pastdue = gp.Variable(m, "pastdue", type="positive", domain=j)
    early = gp.Variable(m, "early", type="positive", domain=j)
    makespan = gp.Variable(m, "makespan", type="positive")
    z = gp.Variable(m, "z", type="binary", domain=[j, i], description="job j runs on machine i")
    y = gp.Variable(m, "y", type="binary", domain=[j, k], description="job j runs before job k")
    start.lo[j] = release[j]
    due_date = gp.Equation(m, "due_date", domain=j)
    due_date[j] = start[j] + duration[j] + early[j] == due[j] + pastdue[j]
    last = gp.Equation(m, "last", domain=j)
    last[j] = start[j] + duration[j] <= makespan
    assign = gp.Equation(m, "assign", domain=j)
    assign[j] = gp.Sum(i, z[j, i]) == 1
    j_first = gp.Equation(m, "j_first", domain=[i, j, k])
    j_first[i, pairs[j, k]] = start[j] + duration[j] <= start[k] + big_m * (3 - y[j, k] - z[j, i] - z[k, i])
    k_first = gp.Equation(m, "k_first", domain=[i, j, k])
    k_first[i, pairs[j, k]] = start[k] + duration[k] <= start[j] + big_m * (2 + y[j, k] - z[j, i] - z[k, i])
    objective = gp.Sum(j, pastdue[j])
    if shorten:
        objective = objective + makespan - gp.Sum(j, early[j])
    model = gp.Model(m, "jobs", equations=m.getEquations(), problem="MIP", sense="min", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    return {
        "one_machine": schedule(["A"], big_m=1000, shorten=False),
        "two_machines": schedule(["A", "B"], big_m=HORIZON, shorten=True),
        "three_machines": schedule(["1", "2", "3"], big_m=HORIZON, shorten=True),
    }


if __name__ == "__main__":
    print(solve())
