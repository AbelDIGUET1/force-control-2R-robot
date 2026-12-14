# Force Control of a 2R Planar Robot

Course project – *Advanced Modelling and Control*, Polytech Montpellier (MEA5, robotics), 2026. Individual work.

A 2R planar robot pushes against an elastic wall. The goal is to **control the contact force** (target: 10 N) instead of the position, which is what a robot needs when it touches a human, a patient or an object.

<p align="center">
  <img src="images/simulink_scheme.png" width="85%" alt="Simulink force control scheme">
</p>

## What I did
- **Theory**: derived the contact-force transfer function and its steady-state value for each controller (Laplace, final value theorem).
- **Simulink**: built the force control loop with an inner **position** loop, using a **P** and then a **PI** force controller.
- **Comparison**: 2 robot impedances (stiff / compliant) × 2 environments (soft 10³ N/m / rigid 10⁴ N/m).
- **Velocity inner loop**: studied the same force control built on a velocity loop instead of a position loop.
- **MATLAB**: forward / inverse kinematic models of the 2R robot and a real-time animation of the arm (`anim_2R.m`).

## Results

| Controller | Steady-state error | 5 % response time | Comment |
|---|---|---|---|
| Position loop + P | ≈ 9 N | 0.35 s (compliant) – 1 s (stiff) | fast, but the wall position disturbs the force |
| Position loop + PI | 0 N | ≈ 2.9 s | exact, but slow |
| Velocity loop + P | 0 N | 0.35 s (compliant) – 1 s (stiff) | exact **and** fast: the best option here |

<p align="center">
  <img src="images/force_response.png" width="95%" alt="Contact force responses">
</p>

Main takeaways:
- A **compliant robot** (low impedance) is about 3× faster and much less oscillating than a stiff one.
- A **rigid environment** increases overshoot (up to ~87 % with the stiff robot), so the gains must be tuned for each environment.
- With a velocity inner loop, a simple P controller is enough to cancel the static error.

## Repository structure
```
matlab/
  bloc_sim_cmd_pos_X.slx   Simulink model (force control, position inner loop)
  MGD.m / MGI.m            forward / inverse kinematic model of the 2R robot
  anim_2R.m                real-time animation of the robot
  test_anim_2R.m           animation test (circle, then targets)
python/
  force_control_sim.py     Python re-implementation of the 3 controllers (regenerates the figure and the table)
report/
  CR_commande_en_effort.pdf  full report (in French)
```

## Run
- MATLAB: run `matlab/test_anim_2R.m`, or open the Simulink model.
- Python: `pip install numpy scipy matplotlib`, then `python python/force_control_sim.py`.

## Tools
MATLAB · Simulink · Python (NumPy, SciPy, Matplotlib) · control theory
