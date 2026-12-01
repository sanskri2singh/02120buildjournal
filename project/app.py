"""Interactive carbon-cycle simulator.

Run from the repository root with:  streamlit run project/app.py
"""

import streamlit as st  # pyright: ignore[reportMissingImports]

import carbon

st.set_page_config(page_title="Volcanoes or Microbes?", layout="wide")

st.title("Volcanoes or Microbes?")
st.caption("Modeling the end-Permian carbon crisis · 02-120 final project")

# ---- Sidebar: model inputs ----
# Every sidebar widget has a key. Resetting deletes those keys from the session,
# so on the rerun each widget starts again from its default value.
SETTING_KEYS = ["Mi", "kb", "d_i", "volcanoes_on", "F", "d_F", "Ai", "beta0", "k0", "k1", "c", "A_max", "nickel", "s_nickel", "t_end", "dt", "d_microbe"]


def reset_settings() -> None:
    for key in SETTING_KEYS:
        st.session_state.pop(key, None)


st.sidebar.button("Reset all settings", on_click=reset_settings)

st.sidebar.header("Ocean")
Mi = st.sidebar.slider("Starting carbon (Mi)", 0.0, 10.0, 1.0, 0.1, key="Mi")
kb = st.sidebar.slider("Burial rate constant (kb)", 0.01, 1.0, 0.1, 0.01, key="kb")
d_i = st.sidebar.slider("Starting ocean δ13C (‰)", -5.0, 5.0, 0.0, 0.5, key="d_i")

st.sidebar.header("Volcanic source")
volcanoes_on = st.sidebar.checkbox("Volcanoes on", value=True, key="volcanoes_on")
F = st.sidebar.slider("Volcanic input rate (F)", 0.0, 2.0, 0.5, 0.05, disabled=not volcanoes_on, key="F")
if not volcanoes_on:
    F = 0.0
d_F = st.sidebar.slider("Volcanic δ13C (‰)", -10.0, 0.0, -5.0, 0.5, disabled=not volcanoes_on, key="d_F")

st.sidebar.header("Microbial source (Rothman Eq. 5)")
Ai = st.sidebar.slider("Starting methane (Ai)", 0.0, 5.0, 0.0, 0.1, key="Ai")
beta0 = st.sidebar.slider("Starting metabolic rate (β0)", 0.0, 1.0, 0.1, 0.01, key="beta0")
k0 = st.sidebar.slider("Starting population (k0)", 0.0, 2.0, 1.0, 0.1, key="k0")
k1 = st.sidebar.slider("Population growth per methane (k1)", 0.0, 0.5, 0.1, 0.01, key="k1")
c = st.sidebar.slider("Ocean carbon per unit of methane (c)", 0.0, 0.02, 0.005, 0.001, format="%.3f", key="c")
A_max = st.sidebar.slider("Methane when the burst ends (A_max)", 10.0, 1000.0, 100.0, 10.0, key="A_max")
d_microbe = st.sidebar.radio(
    "δ13C of the microbes' carbon",
    [-28.0, -60.0],
    format_func=lambda v: f"{v:g}‰ (organic carbon, Rothman)" if v == -28.0 else f"{v:g}‰ (methane itself)",
    key="d_microbe",
)

st.sidebar.header("Nickel (sets β1)")
nickel = st.sidebar.slider("Nickel level (× background)", 0.0, 7.0, 3.0, 0.25, key="nickel")
s_nickel = st.sidebar.slider("Microbes' nickel sensitivity (s)", 0.0, 0.05, 0.025, 0.005, format="%.3f", key="s_nickel")
beta1 = carbon.beta1_from_nickel(nickel, s_nickel)
st.sidebar.caption(f"β1 = s × (nickel − 1) = {beta1:.4f}")

st.sidebar.header("Simulation")
t_end = st.sidebar.slider("Run length (t_end)", 1.0, 100.0, 80.0, 1.0, key="t_end")
dt = st.sidebar.select_slider("Time step (dt)", options=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5], value=0.01, key="dt")

# ---- Run the model ----
times, carbonamounts, deltas = carbon.simulate(Mi, F, kb, t_end, dt, d_i, d_F)
exact = [carbon.exact_solution(t, Mi, F, kb) for t in times]
growth = [carbon.findrate(F, kb, M) for M in carbonamounts]
largest_gap = max(abs(e - M) for e, M in zip(exact, carbonamounts))

microbe_times, methane = carbon.simulate_microbe(Ai, beta0, beta1, k0, k1, t_end, dt, A_max)
a0, a1, a2 = carbon.microbe_coefficients(beta0, beta1, k0, k1)
blew_up = microbe_times[-1] < t_end - dt / 2

# Step 5: the three scenarios, each against a calm ocean held steady by a background input
background = kb * Mi
scenarios = {
    "volcanoes alone": (F, 0.0),
    "microbes alone": (0.0, c),
    "both": (F, c),
}
runs = {}
for name, (F_run, c_run) in scenarios.items():
    runs[name] = carbon.simulate_ocean(Mi, F_run, kb, Ai, beta0, beta1, k0, k1, c_run, t_end, dt,
                                       d_i, d_F, d_microbe, A_max, background)
compare_times = runs["both"][0]

# ---- Summary numbers ----
col1, col2, col3 = st.columns(3)
col1.metric("Final carbon", f"{carbonamounts[-1]:.3f}")
col2.metric("Steady state (F/kb)", f"{F / kb:.3f}")
col3.metric("Largest gap from exact", f"{largest_gap:.2g}")

# ---- Plots ----
st.subheader("Ocean carbon over time")
st.line_chart(
    {"time": times, "simulated": carbonamounts, "exact": exact},
    x="time",
    y=["simulated", "exact"],
    x_label="time",
    y_label="ocean carbon (M)",
)

st.subheader("Growth rate (dM/dt)")
st.line_chart(
    {"time": times, "dM/dt": growth},
    x="time",
    y="dM/dt",
    x_label="time",
    y_label="dM/dt",
)
st.caption(
    "With a steady volcanic source, growth always slows down over time. "
    "Rothman et al. (2014) argue the end-Permian record shows growth speeding up, "
    "which needs a source that is itself growing, like a spreading microbe."
)

st.subheader("Carbon isotopes (δ13C)")
st.line_chart(
    {"time": times, "δ13C": deltas},
    x="time",
    y="δ13C",
    x_label="time",
    y_label="ocean δ13C (‰)",
)
st.caption(
    "Adding volcanic carbon pulls the ocean's δ13C toward the volcanic value. "
    "Because the ocean's δ13C is an amount-weighted average, it can never fall below "
    "the lightest carbon being added. The rocks at Meishan record a drop of about 7‰."
)

st.subheader("Microbial methane (Rothman et al. 2014, Eq. 5)")
st.latex(r"\frac{dA}{dt} = a_0 + a_1 A + a_2 A^2")
m1, m2, m3, m4 = st.columns(4)
m1.metric("a0 = β0·k0", f"{a0:.3g}")
m2.metric("a1 = β1·k0 + β0·k1", f"{a1:.3g}")
m3.metric("a2 = β1·k1", f"{a2:.3g}")
m4.metric("Blow-up time (tc)", f"{microbe_times[-1]:.1f}" if blew_up else "not reached")

microbe_chart = {"time": microbe_times, "simulated A": methane}
microbe_lines = ["simulated A"]
if beta1 == 0:
    microbe_chart["exact exponential"] = [
        carbon.exact_microbe_constant_beta(t, Ai, beta0, k0, k1) for t in microbe_times
    ]
    microbe_lines.append("exact exponential")
st.line_chart(
    microbe_chart,
    x="time",
    y=microbe_lines,
    x_label="time",
    y_label="methane produced (A)",
)
st.caption(
    "With β1 = 0 each microbe works at a constant rate and methane grows exponentially "
    "(the exact solution is drawn for comparison). With β1 > 0 the A² term takes over and "
    "methane blows up at a finite time tc, faster than any exponential. Rothman et al. "
    f"find this in the rock record. The run stops once A passes A_max = {A_max:g}. "
    "Unlike the volcano, where burial (−kb·M) slows growth down, the microbe's +a1·A and "
    "+a2·A² terms feed on themselves."
)

# ---- Step 5: volcanoes vs microbes ----
st.header("Volcanoes or microbes?")
st.write(
    "All three runs start from the same calm ocean, held steady by a background input "
    f"(rivers and weathering) of kb·Mi = {background:.3g} at the starting δ13C. "
    "Then volcanoes, microbes, or both add carbon on top. The microbes' carbon is "
    "c × the methane they make (Rothman's M ∝ A), and their burst ends at A_max."
)

drop_cols = st.columns(3)
for col, name in zip(drop_cols, scenarios):
    _, M_run, d_run, _ = runs[name]
    col.metric(
        f"{name}: largest δ13C drop",
        f"{d_i - min(d_run):.2f}‰",
        help=f"Peak carbon {max(M_run):.3g} (started at {Mi:g})",
    )

st.subheader("Ocean carbon")
st.line_chart(
    {"time": compare_times, **{name: runs[name][1] for name in scenarios}},
    x="time",
    y=list(scenarios),
    x_label="time",
    y_label="ocean carbon (M)",
)
st.subheader("Ocean δ13C")
st.line_chart(
    {"time": compare_times, **{name: runs[name][2] for name in scenarios}},
    x="time",
    y=list(scenarios),
    x_label="time",
    y_label="ocean δ13C (‰)",
)
st.caption(
    "Volcanic carbon (about −5‰) can never pull the ocean below −5‰, however much is added, "
    "because the ocean's δ13C is an amount-weighted average. A microbial burst adding about "
    "30–40% to the ocean's carbon, at −28‰, gives a sudden drop of about 7‰, as recorded "
    "at Meishan. Rothman et al. find the same: ocean carbon grew by 30–40%."
)

# ---- Step 7: the nickel trigger ----
st.header("How much nickel triggers a burst?")
levels = [0.25 * i for i in range(4, 29)]
sweep_dt = max(dt, 0.01)
sweep_end = 300.0
bursts = carbon.nickel_sweep(levels, s_nickel, Ai, beta0, k0, k1, sweep_end, sweep_dt, A_max)
st.line_chart(
    {"nickel (× background)": levels, "burst time": [t if t > 0 else None for t in bursts]},
    x="nickel (× background)",
    y="burst time",
    x_label="nickel (× background)",
    y_label=f"time for methane to reach A_max = {A_max:g}",
)
this_burst = carbon.burst_time(Ai, beta0, beta1, k0, k1, sweep_end, sweep_dt, A_max)
st.metric(
    f"Burst time at {nickel:g}× nickel",
    f"{this_burst:.1f}" if this_burst > 0 else f"none by t = {sweep_end:g}",
)
st.caption(
    "Rothman et al. name nickel from Siberian volcanism as the trigger but leave it out of "
    "their equations. Here only nickel above background speeds the microbes up: "
    "β1 = s × (nickel − 1). At background nickel (1×) growth is plain exponential and slow. "
    "Meishan shows nickel 2–7× background just before the δ13C drop, and over that range the "
    "burst comes much sooner. This link between nickel and β1 is this project's assumption."
)

