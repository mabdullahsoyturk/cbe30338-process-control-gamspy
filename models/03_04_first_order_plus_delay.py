"""First-order plus time delay model fitted to a step response (notebook 03.04).

The gain, time constant and delay minimise the integral absolute error. The model
output is zero before the delay, which is not smooth in the delay. Therefore one
smooth problem is solved for every pair of neighbouring samples that may enclose
the delay. The data are the exact step response of 0.05 (1 - 2s) / (5s + 1)^2.
"""

import gamspy as gp
import gamspy.math as gpm
import numpy as np

TIME = np.linspace(0, 35, 100)
STEP = 10  # size of the input step
RESPONSE = 0.05 * (1 - np.exp(-TIME / 5) * (1 + TIME / 5) - 0.08 * TIME * np.exp(-TIME / 5)) / STEP
SCALE = 1000


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(len(TIME)), description="samples")
    active = gp.Set(m, "active", domain=t, description="samples after the delay")
    time = gp.Parameter(m, "time", domain=t, records=TIME)
    data = gp.Parameter(m, "data", domain=t, records=SCALE * RESPONSE)
    gain = gp.Variable(m, "gain", type="positive", description="scaled gain")
    tau = gp.Variable(m, "tau", type="positive")
    delay = gp.Variable(m, "delay", type="positive")
    error = gp.Variable(m, "error", type="positive", domain=t, description="absolute error")
    model_output = gain * (1 - gpm.exp((delay - time[t]) / tau))
    above = gp.Equation(m, "above", domain=t)
    above[t] = error[t] >= model_output.where[active[t]] - data[t]
    below = gp.Equation(m, "below", domain=t)
    below[t] = error[t] >= data[t] - model_output.where[active[t]]
    fit = gp.Model(
        m,
        "fit",
        equations=[above, below],
        problem="NLP",
        sense="min",
        objective=gp.Sum(t, error[t]) * TIME[-1] / len(TIME),
    )
    tau.lo[...] = 0.1
    best = None
    for first in range(5, 25):  # first sample after the delay
        active[t] = gp.Ord(t) > first
        delay.lo[...], delay.up[...] = TIME[first - 1], TIME[first]
        gain.l[...], tau.l[...], delay.l[...] = 5, 8, TIME[first]
        error.l[t] = 1
        fit.solve(solver="conopt")
        assert fit.status == gp.ModelStatus.OptimalLocal
        if best is None or fit.objective_value < best["iae"] * SCALE:
            best = {
                "iae": fit.objective_value / SCALE,
                "K": float(gain.toValue()) / SCALE,
                "tau": float(tau.toValue()),
                "tau_d": float(delay.toValue()),
            }
    return best


if __name__ == "__main__":
    print(solve())
