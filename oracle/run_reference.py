"""Run the original notebooks and record their results in oracle/expected.json.

    python oracle/run_reference.py <checkout of CBE30338> [name ...]

The cells listed in CASES are executed from the checkout. Changes for current
package versions are listed as patches. cbc and ipopt must be on the PATH.
"""

import json
import sys
from pathlib import Path

from _notebook import run

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = Path(sys.argv[1]).resolve() / "notebooks"
EXPECTED = ROOT / "oracle" / "expected.json"

PATCHES = [
    ("'glpk'", "'cbc'"),
    (", executable=ipopt_executable", ""),
    ("method='backwards'", "scheme='BACKWARD'"),
    ("nfe=50, method='BACKWARD'", "nfe=50, scheme='BACKWARD'"),
    (", method='BACKWARD'", ""),
    ("display(", "print("),
]
IMPORTS = """
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from numpy import linspace
from math import pi
from pyomo.environ import *
from pyomo.dae import *
from pyomo.dae.simulator import Simulator
"""
# exact step response of 0.05 (1 - 2s) / (5s + 1)^2 on the time grid of the control package
STEP_RESPONSE = """
ts = np.linspace(0, 35, 100)
ys = 0.05*(1 - np.exp(-ts/5)*(1 + ts/5) - 0.08*ts*np.exp(-ts/5))/(120 - 110)
from scipy.optimize import minimize
options = {'xatol': 1e-12, 'fatol': 1e-15, 'maxiter': 20000, 'maxfev': 20000}
best = None
for K in (0.0045, 0.005, 0.0055):
    for tau in (6, 8, 10):
        for tau_d in (3, 4, 5):
            fit = minimize(err, [K, tau, tau_d], args=(ts, ys), method='Nelder-Mead', options=options)
            fit = minimize(err, fit.x, args=(ts, ys), method='Nelder-Mead', options=options)
            if best is None or fit.fun < best.fun:
                best = fit
"""
# best local optimum of several random starts
SEARCH = """
import logging, random
logging.getLogger('pyomo').setLevel(logging.CRITICAL)
best = float('inf')
for seed in range(40):
    random.seed(seed)
    size = (0.05, 0.1, 0.3, 1)[seed % 4]
    for v in m.component_data_objects(Var, active=True):
        if 'dot' not in v.name:
            v.value = random.uniform(-size, size)
    try:
        results = SolverFactory('ipopt').solve(m, options={'max_iter': 2000})
    except Exception:
        continue
    if str(results.solver.termination_condition) == 'optimal':
        best = min(best, m.obj())
"""

CASES = {
    "03_04_first_order_plus_delay": {
        "source": "03.04-Fitting-First-Order-plus-Time-Delay-to-Step-Response",
        "steps": [
            IMPORTS,
            "ts, ys = np.linspace(0, 1, 2), np.zeros(2)",
            21,
            23,
            (
                STEP_RESPONSE,
                {"iae": "float(best.fun)", **{k: f"float(best.x[{n}])" for n, k in enumerate(["K", "tau", "tau_d"])}},
            ),
        ],
        "rtol": 1e-4,
        "note": "The step response was computed from its closed form instead of with the control package; it gives the "
        "same error as printed in the notebook for its first guess (0.0077632). The error function of the notebook "
        "was minimised with Nelder-Mead from 27 starts. The single search of the notebook stops earlier, at "
        "K = 0.00512, tau = 8.04, tau_d = 4.61.",
    },
    "06_03_refinery": {
        "source": "06.03-Linear-Programming",
        "patches": [("print(results.message)", "")],
        "steps": [
            (
                5,
                {
                    "objective_2001": "float(-results.fun)",
                    "crude_2001": "dict(zip(('crude_1', 'crude_2'), map(float, results.x[:2])))",
                    "products_2001": "dict(zip(('gasoline', 'kerosene', 'fuel_oil', 'residual'), "
                    "map(float, results.x[2:])))",
                },
            ),
            (
                "b_ub[1] = 2000\nresults = linprog(c, A_ub, b_ub, A_eq, b_eq)",
                {
                    "objective": "float(-results.fun)",
                    "crude": "dict(zip(('crude_1', 'crude_2'), map(float, results.x[:2])))",
                    "value_of_kerosene_limit": "float(-results.ineqlin.marginals[1])",
                },
            ),
        ],
        "note": "The notebook solves the case with a limit of 2001; the case with 2000 is the model of 06.99, which "
        "prints 573517.24.",
    },
    "06_05_integer_production": {
        "source": "06.05-Linear-Programming-in-Pyomo",
        "steps": [IMPORTS, (5, {"objective": "model.maxprofit()", "x": "[model.x[i]() for i in idx]"})],
        "note": "The output stored in the notebook (0 and 80 units) does not belong to its code.",
    },
    "06_05_coin_change": {
        "source": "06.05-Linear-Programming-in-Pyomo",
        "steps": [IMPORTS, 7, (10, {"cents_83": "{c: model.x[c]() for c in data}"})],
        "extra": ("06.99-Pyomo-Examples", [IMPORTS, (17, {"cents_1034": "make_change(1034, coins)"})]),
    },
    "07_01_pharmacokinetics": {
        "source": "07.01-Simulation-and-Optimal-Control-in-Pharmacokinetics",
        "steps": [
            IMPORTS,
            (11, {"setpoint": "model.obj()", "setpoint_c": "Csim[::10]"}),
            (14, {"target": "model.obj()"}),
        ],
        "rtol": 1e-5,
        "atol": 1e-4,
    },
    "07_03_pendulum": {
        "source": "07.03-Simulation-in-Pyomo",
        "patches": [
            ("integrator='vode')", "integrator='lsoda', integrator_options=TOL)"),
            ("numpoints=100", "numpoints=101"),
        ],
        "steps": [
            "TOL = {'rtol': 1e-11, 'atol': 1e-12, 'nsteps': 100000}",
            IMPORTS,
            3,
            "plot_result = lambda *args: None",
            (
                4,
                {
                    "omega": "[float(v) for v in profiles[::10, [str(v.parent_component() if hasattr(v, "
                    "'parent_component') else v).split('[')[0] for v in sim.get_variable_order()].index('omega')]]",
                    "theta": "[float(v) for v in profiles[::10, [str(v.parent_component() if hasattr(v, "
                    "'parent_component') else v).split('[')[0] for v in sim.get_variable_order()].index('theta')]]",
                },
            ),
        ],
        "rtol": 1e-4,
        "atol": 1e-5,
        "note": "scipy simulation of the notebook with tighter tolerances and 101 output points, compared every time "
        "unit.",
    },
    "07_05_first_order_step": {
        "source": "07.05-First-Order-System-in-Pyomo",
        "patches": [("[model.y[t]() for t in model.y]", "[model.y[t]() for t in model.t]")],
        "steps": [IMPORTS, (4, {"y": "y[::5]"})],
        "atol": 1e-5,
    },
    "07_06_path_planning_car": {
        "source": "07.06-Path-Planning-for-a-Simple-Car",
        "patches": [("SolverFactory('ipopt').solve(m).write()", "pass")],
        "steps": [IMPORTS, 8, (SEARCH, {"objective": "best"})],
        "rtol": 1e-5,
        "note": "Local optimum: the best of 40 random ipopt starts of the notebook's model.",
    },
    "07_08_path_constraints": {
        "source": "07.08-Path-Constraints",
        "steps": [IMPORTS, 4, (5, {"objective": "m.obj()", "x1_final": "m.x1[1]()"})],
        "rtol": 1e-5,
    },
    "09_01_state_task_network": {
        "source": "09.01-Scheduling-Multipurpose-Batch-Processes-using-State--Task-Networks",
        "steps": [
            IMPORTS,
            5,
            9,
            10,
            12,
            14,
            (16, {"objective": "model.Obj()", "value": "model.Value()", "cost": "model.Cost()"}),
        ],
    },
    "09_03_machine_bottleneck": {
        "source": "09.03-Machine-Bottleneck",
        "patches": [
            ("df = pd.DataFrame(JOBS)", "df = pd.DataFrame(JOBS).astype(object)"),
            ("df['Total'] = df.sum(axis=1)", "df['Total'] = None"),
            ("if m.z[j,mach]]", "if m.z[j,mach]() > 0.5]"),
        ],
        "steps": [
            IMPORTS,
            4,
            (10, {"one_machine": "solved[-1].OBJ()"}),
            14,
            (15, {"two_machines": "solved[-1].OBJ()"}),
            ("JOBS = schedule_machines(JOBS, ['1', '2', '3'])", {"three_machines": "solved[-1].OBJ()"}),
        ],
    },
}


def main(names):
    expected = json.loads(EXPECTED.read_text()) if EXPECTED.exists() else {}
    for name, case in CASES.items():
        if names and name not in names:
            continue
        patches = [*case.get("patches", []), *PATCHES]
        values = run(NOTEBOOKS / (case["source"] + ".ipynb"), case["steps"], patches)
        if "extra" in case:
            source, steps = case["extra"]
            values |= run(NOTEBOOKS / (source + ".ipynb"), steps, patches)
        entry = {"source": f"notebooks/{case['source']}.ipynb", "kind": "executed"}
        entry |= {k: case[k] for k in ("note", "rtol", "atol") if k in case}
        expected[f"models/{name}.py"] = entry | {"expected": values}
        print(name, {k: v for k, v in values.items() if not isinstance(v, (list, dict))}, flush=True)
    EXPECTED.write_text(json.dumps(dict(sorted(expected.items())), indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[2:])
