# CBE 30338 Chemical Process Control in GAMSPy

GAMSPy translations of the optimization models in the notebooks of
[CBE 30338 Chemical Process Control](https://github.com/jckantor/CBE30338) by
Jeffrey C. Kantor: linear and integer programs, optimal control with discretised
differential equations, model fitting and scheduling.

Translated from `jckantor/CBE30338` at commit
`93418114a42775804cd419126e6e1d09f609ee3d`. Only the code was translated, not the
text and figures. This is an independent adaptation, not affiliated with the author
of the course.

The course shares many models with the ND Pyomo Cookbook by the same author. They
are in [nd-pyomo-cookbook-gamspy](https://github.com/mabdullahsoyturk/nd-pyomo-cookbook-gamspy) and are not repeated here; see the
list below.

## Usage

```sh
uv sync
uv run gamspy install solver ipopt --use-uv
uv run python models/07_08_path_constraints.py   # run one model
uv run pytest -n 4                               # compare every model with its reference value
```

CPLEX and CONOPT come with GAMSPy; the second command adds IPOPT. Some models need
a full or academic GAMSPy license because of their size.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares
them with `oracle/expected.json`, which was recorded by running the cells of the
original notebooks with Pyomo, cbc, ipopt and scipy:

```sh
uv run --group oracle python oracle/run_reference.py <checkout of CBE30338>
```

The `note` of an entry says what had to be changed to run the notebook.

GAMSPy has no automatic transformation for differential equations, so finite
differences and Radau collocation (`_collocation.py`) are written out as equations.

## Differences found in the notebooks

- 03.04: the search stops at an integral absolute error slightly above the minimum
  (K = 0.00512, tau = 8.04, delay = 4.61 instead of 0.00512, 8.15, 4.52).
- 06.05: the stored output of the first model (0 and 80 units) does not belong to
  the code, whose optimum is 40 and 40 units.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [03_04_first_order_plus_delay](models/03_04_first_order_plus_delay.py) | First-order plus time delay model fitted to a step response (notebook 03.04). | `notebooks/03.04-Fitting-First-Order-plus-Time-Delay-to-Step-Response.ipynb` | executed |
| [06_03_refinery](models/06_03_refinery.py) | Crude oil purchases of a refinery (06.03-Linear-Programming; also in 06.99-Pyomo-Examples). | `notebooks/06.03-Linear-Programming.ipynb` | executed |
| [06_05_coin_change](models/06_05_coin_change.py) | Fewest coins for an amount (06.05-Linear-Programming-in-Pyomo; the second amount is in 06.99-Pyomo-Examples). | `notebooks/06.05-Linear-Programming-in-Pyomo.ipynb` | executed |
| [06_05_integer_production](models/06_05_integer_production.py) | Two products in whole units (06.05-Linear-Programming-in-Pyomo, first model). | `notebooks/06.05-Linear-Programming-in-Pyomo.ipynb` | executed |
| [07_01_pharmacokinetics](models/07_01_pharmacokinetics.py) | Infusion of an antibiotic (07.01-Simulation-and-Optimal-Control-in-Pharmacokinetics). | `notebooks/07.01-Simulation-and-Optimal-Control-in-Pharmacokinetics.ipynb` | executed |
| [07_03_pendulum](models/07_03_pendulum.py) | Damped pendulum released near the upright position (07.03-Simulation-in-Pyomo). | `notebooks/07.03-Simulation-in-Pyomo.ipynb` | executed |
| [07_05_first_order_step](models/07_05_first_order_step.py) | First-order system with a step input after five time units (07.05-First-Order-System-in-Pyomo). | `notebooks/07.05-First-Order-System-in-Pyomo.ipynb` | executed |
| [07_06_path_planning_car](models/07_06_path_planning_car.py) | Path planning for a car with a limited steering rate (07.06-Path-Planning-for-a-Simple-Car). | `notebooks/07.06-Path-Planning-for-a-Simple-Car.ipynb` | executed |
| [07_08_path_constraints](models/07_08_path_constraints.py) | Optimal control with an inequality on the state path (07.08-Path-Constraints). | `notebooks/07.08-Path-Constraints.ipynb` | executed |
| [09_01_state_task_network](models/09_01_state_task_network.py) | Multipurpose batch plant as a state-task network (notebook 09.01). | `notebooks/09.01-Scheduling-Multipurpose-Batch-Processes-using-State--Task-Networks.ipynb` | executed |
| [09_03_machine_bottleneck](models/09_03_machine_bottleneck.py) | Seven jobs on one, two and three machines with big-M constraints (09.03-Machine-Bottleneck). | `notebooks/09.03-Machine-Bottleneck.ipynb` | executed |

Files that start with `_` hold data and equations shared by several models.

## Not translated

Already translated in [nd-pyomo-cookbook-gamspy](https://github.com/mabdullahsoyturk/nd-pyomo-cookbook-gamspy):

| Notebook | Notebook there |
|---|---|
| 06.01 Unconstrained scalar optimization; first model of 06.99 | 06.01, 06.02 |
| 06.02, 06.04 Linear production model; last model of 06.99 | 02.01, 02.02 |
| 06.06 Linear blending problem | 02.03 |
| 06.07 Cold weather fuel | 02.04 |
| 06.08 Gasoline blending | 02.05 (the three variants are its exercises) |
| 07.02 Soft landing | 06.04 |
| 07.04 Exothermic CSTR | 05.02 |
| 07.07 Transient heat transfer | 05.03 (its planar model uses another difference scheme) |

No optimization model:

- 01.x, A.x: Python introduction and tools.
- 02.x, 03.00 to 03.03, 03.05 to 03.08: process models, simulation, linearisation.
- 03.09 (two files): simulation of epidemic models. One cell minimises a function
  of one variable, only to bracket a root.
- 04.x, 05.x: PID control and frequency-domain design. Controllers are tuned with
  rules, not by optimization.
- 08.00, 08.01: chapter page on predictive control, interpolation of signals.
- 09.00, 09.02: chapter page, description of state-task networks without code.
- 06.00, 07.00: chapter pages.
- B.x: student projects (simulation and a drone).

## License

The code is under the MIT license, as the code of the original. The copyright
notice is kept in [LICENSE](LICENSE). The text of the notebooks has its own license
(CC BY-NC-ND) and is not part of this repository.
