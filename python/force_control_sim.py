"""Force control of a 2R robot in contact with an elastic wall (x axis only).

Re-implementation in Python of the Simulink models, used to regenerate the figures.
Robot:        L*x'' + B*x' + K*x = K*xf     (position inner loop)
              L*x'' + B*x'       = K*xf     (velocity inner loop)
Controller:   xf = Cf(fd - fe),  Cf = P or PI
Environment:  fe = kex * (x - xe)
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

XE = 0.80528          # wall position [m]
FD = 10.0             # desired force [N]
KP, KI = 0.09, 0.09   # controller gains

ROBOTS = {"stiff robot": (500, 3000, 2500), "compliant robot": (100, 1500, 250)}  # (lambda, b, k)
ENVS = {"soft env.": 1e3, "rigid env.": 1e4}                                      # kex [N/m]


def simulate(robot, kex, mode, T=10.0):
    """mode: 'P' or 'PI' (position inner loop), 'vel' (velocity inner loop + P)."""
    lam, b, k = robot

    def dyn(t, s):
        x, v, integ = s
        e = FD - kex * (x - XE)
        xf = KP * e + (KI * integ if mode == "PI" else 0.0)
        stiffness = 0.0 if mode == "vel" else k * x
        return [v, (k * xf - b * v - stiffness) / lam, e]

    sol = solve_ivp(dyn, [0, T], [XE, 0.0, 0.0], max_step=1e-3, rtol=1e-8)
    return sol.t, kex * (sol.y[0] - XE)


def metrics(t, f):
    final = f[-1]
    outside = np.where(np.abs(f - final) > 0.05 * abs(final))[0]
    t5 = t[outside[-1]] if len(outside) else 0.0
    return final, t5, (f.max() - final) / final * 100


if __name__ == "__main__":
    for rn, r in ROBOTS.items():
        for en, ke in ENVS.items():
            for m in ["P", "PI", "vel"]:
                fin, t5, ov = metrics(*simulate(r, ke, m))
                print(f"{rn:16s} {en:11s} {m:3s}  error={FD - fin:5.2f} N  t5%={t5:4.2f} s  overshoot={ov:3.0f} %")

    labels = {"P": "Position loop + P", "PI": "Position loop + PI", "vel": "Velocity loop + P"}
    colors = {"P": "#d62728", "PI": "#1f77b4", "vel": "#2ca02c"}
    fig, axs = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, (rn, en) in zip(axs, [("compliant robot", "soft env."), ("stiff robot", "rigid env.")]):
        for m in ["P", "PI", "vel"]:
            t, f = simulate(ROBOTS[rn], ENVS[en], m, T=5)
            ax.plot(t, f, color=colors[m], lw=1.8, label=labels[m])
        ax.axhline(FD, ls="--", color="k", lw=1, label="Desired force (10 N)")
        ax.set_title(f"{rn.capitalize()}, {en.replace('env.', 'environment')}")
        ax.set_xlabel("time [s]")
        ax.grid(alpha=0.3)
    axs[0].set_ylabel("contact force $f_e$ [N]")
    axs[0].legend(fontsize=8, loc="lower right")
    plt.tight_layout()
    plt.savefig("force_response.png", dpi=130)
    plt.show()
