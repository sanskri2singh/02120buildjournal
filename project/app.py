"""Interactive carbon-cycle simulator.

Run from the repository root with:  streamlit run project/app.py
"""

import streamlit as st  # pyright: ignore[reportMissingImports]

import carbon

st.set_page_config(page_title="Volcanoes or Microbes?", layout="wide")

# What each control does to the graphs. Used for the "?" tooltips in the sidebar
# and for the "What each slider does" guide, so the two always match.
HELP = {
    "Mi": "How much carbon the ocean starts with. It sets where the carbon curves begin. "
          "A bigger ocean dilutes whatever is added, so both δ13C drops in the comparison get smaller.",
    "kb": "The fraction of ocean carbon buried on the seafloor per unit of time. Higher: the volcano's "
          "carbon levels off lower (at F/kb) and sooner, and the microbial δ13C drop gets smaller because "
          "some of the light carbon is buried during the burst.",
    "d_i": "The ocean's δ13C before anything happens. It shifts where every δ13C curve starts; "
           "the drops are measured from here.",
    "volcanoes_on": "Turn the volcanic carbon on or off. Off sets F to 0.",
    "F": "How much carbon volcanoes add per unit of time. Higher: carbon climbs higher (to F/kb) and the "
         "volcanic δ13C drop gets closer to the volcanic value, but never past it.",
    "d_F": "The δ13C of volcanic carbon (about −5‰ in reality). Lower: the volcano's δ13C curve can fall "
           "further. It is the floor the volcano can never go below.",
    "Ai": "Methane already made at the start. A head start: the burst comes sooner.",
    "beta0": "How fast each microbe makes methane at the start. Higher: the burst comes sooner.",
    "k0": "How many microbes there are at the start. Higher: the burst comes sooner.",
    "k1": "How much the microbe population grows per unit of methane made. Higher: the burst comes "
          "sooner and sharper, because a2 = β1·k1 gets bigger.",
    "c": "How much ocean carbon each unit of methane adds (Rothman's M ∝ A). It doesn't change the methane "
         "curve. Higher: a bigger carbon bump and a bigger δ13C drop in the comparison.",
    "A_max": "The methane level at which the burst ends (the microbes run out of something). Higher: the "
             "microbes add more carbon in total, so the δ13C drop is bigger. The burst time barely changes.",
    "d_microbe": "The δ13C of the microbes' carbon. −28‰ is the organic carbon it came from (Rothman). "
                 "−60‰ is methane itself, which roughly doubles the δ13C drop for the same carbon.",
    "nickel": "Nickel relative to normal (1×). Only nickel above 1× speeds the microbes up: β1 = s × (nickel − 1). "
              "Higher: the burst comes sooner and sharper. At 1× or below there is no blow-up, only slow "
              "exponential growth.",
    "s": "How strongly the microbes respond to extra nickel. Higher: each unit of nickel speeds them up more, "
         "so the burst comes sooner at every nickel level and the nickel chart shifts down.",
    "t_end": "How long each run lasts. It only changes how much of the story you see. If it's shorter than "
             "the burst time, the burst won't appear.",
    "dt": "The size of each time step. Smaller: more accurate but slower. The 'Largest gap from exact' number "
          "shrinks in proportion. Try 0.5 to see Euler's method visibly drift from the exact curve.",
}

st.title("Volcanoes or Microbes?")
st.caption("Modeling the end-Permian carbon crisis · 02-120 final project")

st.markdown(
    "About **252 million years ago**, at the end of the Permian period, Earth had its largest mass "
    "extinction: most species in the ocean died within about 20,000 years. Seafloor limestone at "
    "Meishan, China, records that at the same moment the ocean filled with **light carbon** "
    "(carbon rich in ¹²C), and its δ13C fell by about **7‰**. Two suspects could have released it: "
    "**volcanoes** (the Siberian Traps eruptions) or **microbes** that make methane. This app "
    "simulates both and asks which one matches the rocks."
)

with st.expander("Background: the science behind the model"):
    st.markdown(
        """
**Carbon fingerprints (δ13C).** Carbon comes in a light form (¹²C) and a heavy form (¹³C).
δ13C measures how much ¹³C a sample has compared with a standard, in parts per thousand (‰).
Life prefers ¹²C, so carbon made by living things is light:

| Carbon from | δ13C |
| --- | --- |
| The ocean before the event | about 0‰ |
| Volcanoes | about −5‰ |
| Dead organic matter, eaten by microbes | about −28‰ |
| Methane itself | about −60‰ |

When carbon is added to the ocean, the ocean's δ13C becomes an amount-weighted average of the two.
An average can never be lighter than the lightest thing in it, so volcanic carbon can never pull
the ocean below −5‰.

**The shape of the curve.** Rothman et al. (2014, *PNAS*) reconstructed how fast carbon was
added and found it grew *faster than exponentially*. A volcano adds carbon while burial removes
it, so its growth always slows down. Only a source that feeds on itself can speed up like that.

**The suspect: *Methanosarcina*.** Rothman et al. propose that this methane-making microbe had
just gained a faster way to eat acetate, and spread explosively. More methane meant more room
for microbes, and each microbe got faster as the event went on, so methane production
blew up (Rothman's Eq. 5).

**The trigger: nickel.** The microbe's methane-making enzymes need nickel. The Siberian Traps
eruptions released huge amounts of it, and the Meishan rocks show nickel at 2–7× its normal
level just before the δ13C drop. Rothman et al. name nickel as the trigger but leave it out of
their equations. This app adds it: more nickel makes the microbes speed up faster.

**Units are arbitrary.** Like Rothman's argument, the model is about the *shape* of the curves
and the *size* of the δ13C drop, not exact amounts of carbon.
"""
    )

with st.expander("What each slider does"):
    st.markdown(
        "Every slider in the sidebar also has a **?** with this text. "
        "**Reset all settings** at the top of the sidebar puts everything back."
    )
    guide = [
        ("Ocean", [("Starting carbon (Mi)", "Mi"), ("Burial rate constant (kb)", "kb"),
                   ("Starting ocean δ13C", "d_i")]),
        ("Volcanoes", [("Volcanoes on", "volcanoes_on"), ("Volcanic input rate (F)", "F"),
                       ("Volcanic δ13C", "d_F")]),
        ("Microbes", [("Starting methane (Ai)", "Ai"), ("Starting metabolic rate (β0)", "beta0"),
                      ("Starting population (k0)", "k0"), ("Population growth per methane (k1)", "k1"),
                      ("Ocean carbon per unit of methane (c)", "c"), ("Methane when the burst ends (A_max)", "A_max"),
                      ("δ13C of the microbes' carbon", "d_microbe")]),
        ("Nickel", [("Nickel level", "nickel"), ("Nickel sensitivity (s)", "s")]),
        ("Simulation", [("Run length (t_end)", "t_end"), ("Time step (dt)", "dt")]),
    ]
    for group, items in guide:
        st.markdown(f"**{group}**\n\n" + "\n".join(f"- **{label}:** {HELP[key]}" for label, key in items))

# ---- Sidebar: model inputs ----
# Every sidebar widget has a key. Resetting deletes those keys from the session,
# so on the rerun each widget starts again from its default value.
SETTING_KEYS = ["Mi", "kb", "d_i", "volcanoes_on", "F", "d_F", "Ai", "beta0", "k0", "k1", "c", "A_max", "nickel", "s_nickel", "t_end", "dt", "d_microbe"]


def reset_settings() -> None:
    for key in SETTING_KEYS:
        st.session_state.pop(key, None)


st.sidebar.button("Reset all settings", on_click=reset_settings)

st.sidebar.header("Ocean")
Mi = st.sidebar.slider("Starting carbon (Mi)", 0.0, 10.0, 1.0, 0.1, key="Mi", help=HELP["Mi"])
kb = st.sidebar.slider("Burial rate constant (kb)", 0.01, 1.0, 0.1, 0.01, key="kb", help=HELP["kb"])
d_i = st.sidebar.slider("Starting ocean δ13C (‰)", -5.0, 5.0, 0.0, 0.5, key="d_i", help=HELP["d_i"])

st.sidebar.header("Volcanic source")
volcanoes_on = st.sidebar.checkbox("Volcanoes on", value=True, key="volcanoes_on", help=HELP["volcanoes_on"])
F = st.sidebar.slider("Volcanic input rate (F)", 0.0, 2.0, 0.5, 0.05, disabled=not volcanoes_on, key="F", help=HELP["F"])
if not volcanoes_on:
    F = 0.0
d_F = st.sidebar.slider("Volcanic δ13C (‰)", -10.0, 0.0, -5.0, 0.5, disabled=not volcanoes_on, key="d_F", help=HELP["d_F"])

st.sidebar.header("Microbial source (Rothman Eq. 5)")
Ai = st.sidebar.slider("Starting methane (Ai)", 0.0, 5.0, 0.0, 0.1, key="Ai", help=HELP["Ai"])
beta0 = st.sidebar.slider("Starting metabolic rate (β0)", 0.0, 1.0, 0.1, 0.01, key="beta0", help=HELP["beta0"])
k0 = st.sidebar.slider("Starting population (k0)", 0.0, 2.0, 1.0, 0.1, key="k0", help=HELP["k0"])
k1 = st.sidebar.slider("Population growth per methane (k1)", 0.0, 0.5, 0.1, 0.01, key="k1", help=HELP["k1"])
c = st.sidebar.slider("Ocean carbon per unit of methane (c)", 0.0, 0.02, 0.005, 0.001, format="%.3f", key="c", help=HELP["c"])
A_max = st.sidebar.slider("Methane when the burst ends (A_max)", 10.0, 1000.0, 100.0, 10.0, key="A_max", help=HELP["A_max"])
d_microbe = st.sidebar.radio(
    "δ13C of the microbes' carbon",
    [-28.0, -60.0],
    format_func=lambda v: f"{v:g}‰ (organic carbon, Rothman)" if v == -28.0 else f"{v:g}‰ (methane itself)",
    key="d_microbe",
    help=HELP["d_microbe"],
)

st.sidebar.header("Nickel (sets β1)")
nickel = st.sidebar.slider("Nickel level (× background)", 0.0, 7.0, 3.0, 0.25, key="nickel", help=HELP["nickel"])
s_nickel = st.sidebar.slider("Microbes' nickel sensitivity (s)", 0.0, 0.05, 0.025, 0.005, format="%.3f", key="s_nickel", help=HELP["s"])
beta1 = carbon.beta1_from_nickel(nickel, s_nickel)
st.sidebar.caption(f"β1 = s × (nickel − 1) = {beta1:.4f}")

st.sidebar.header("Simulation")
t_end = st.sidebar.slider("Run length (t_end)", 1.0, 100.0, 80.0, 1.0, key="t_end", help=HELP["t_end"])
dt = st.sidebar.select_slider("Time step (dt)", options=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5], value=0.01, key="dt", help=HELP["dt"])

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
st.info(
    "**Try this:** raise **kb**. Carbon levels off lower and sooner, because the steady state is F/kb. "
    "Raise **F** and it levels off higher. Whatever you do, the growth-rate curve only ever falls: "
    "a volcano can't make carbon grow faster and faster."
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
st.info(
    "**Try this:** set **F** to its maximum. δ13C falls faster, but still stops at the volcanic value. "
    "Only lowering **Volcanic δ13C** lets it fall further."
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
st.info(
    "**Try this:** set **Nickel level** to 1×. β1 becomes 0, the exact exponential appears, and there's "
    "no blow-up within the run. Now raise nickel: the blow-up time tc moves earlier and the curve gets sharper. "
    "Raising **Ai**, **β0**, **k0** or **k1** also brings the burst sooner."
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
st.info(
    "**Try this:** raise **F** as high as it goes. The volcanoes' carbon soars, but their δ13C drop "
    "never passes 5‰. Then switch the microbes' carbon to **−60‰**, or raise **c** or **A_max**: the "
    "microbial drop grows. A bigger starting ocean (**Mi**) or faster burial (**kb**) shrinks both drops."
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

st.info(
    "**Try this:** move the **Nickel level** slider and watch the burst time. Raise **s** and the whole "
    "curve shifts down: the more sensitive the microbes are, the less nickel it takes to trigger a quick burst."
)
