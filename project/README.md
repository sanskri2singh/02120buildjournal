# Volcanoes or Microbes? Modeling the End-Permian Carbon Crisis

An interactive carbon-cycle simulator for the 02-120 Programming for Scientists
final project (Fall 2026).

**Live app:** https://02120buildjournal-esajcewntvbuypem2m6yke.streamlit.app/

## Scientific question

What pushed so much carbon into the end-Permian ocean that it helped cause
Earth's largest mass extinction: volcanic eruptions, a microbial bloom, or both
working together?

Each source leaves a different fingerprint. Volcanoes and microbes add carbon at
different rates over time, and with different carbon isotope signatures (δ13C),
which are recorded in the rocks. This project asks how those fingerprints arise
and whether they can tell the culprits apart.

## Inspiration

The project is inspired by Rothman et al., "Methanogenic burst in the
end-Permian carbon cycle" (*PNAS* 111:5462–5467, 2014). The authors argue that
carbon in the ocean grew faster than exponentially at the extinction. That is
hard to explain with volcanoes alone but fits the explosive spread of a
methane-producing microbe, *Methanosarcina*. They propose that the microbe had
just gained a faster way to make methane, and that nickel from Siberian
volcanism removed the limit on its growth.

The project is a simulation and needs no external data. A copy of the paper is
in `sources/rothman2014.pdf`.

## What the paper says

**The argument is about shape, not amount.** Rothman et al. reconstruct `M`, the
carbon added to the ocean's dissolved inorganic carbon (DIC), as a fraction of
its starting size. Their constraints "derive only from the shape of M(t), not the
quantity of isotopically light carbon required" (p. 5463). This is why the
model can use arbitrary units.

- A single large eruption makes `M` grow sublinearly, because the ocean takes up
  less CO2 as it acidifies.
- Many scattered volcanic vents make `M` grow linearly.
- Methane hydrate release makes `M` grow no faster than linearly.
- The rock record shows `M` growing exponentially or faster.

**Their microbe model (Eqs. 2–6).** `A` is the total methane produced, and the
carbon added to the ocean grows in proportion to it (`M ∝ A`).

| Eq. | Equation | Meaning |
| --- | --- | --- |
| 3 | `dA/dt = β·K` | Methane production = metabolic rate `β` × population. The population is always at its carrying capacity `K`. |
| 2 | `K = k0 + k1·A` | Making methane uses up sulfate and O2, which enlarges the microbes' niche. |
| 4 | `β = β0 + β1·A` | Microbes become more efficient as the event goes on, for example through warming, adaptation, or better access to nutrients. |
| 5 | `dA/dt = a0 + a1·A + a2·A²` | Eqs. 2–4 combined, with `a0 = β0·k0`, `a1 = β1·k0 + β0·k1`, `a2 = β1·k1`. |
| 6 | `A(t) ≈ 1 / (a2·(tc − t))` | Near the critical time `tc`, `A` blows up (superexponential growth). |

With a constant `β` (`β1 = 0`), growth is exponential. With `β1 > 0`, it blows
up at `tc`, which matches the rock record. The paper gives no values for `k0`,
`k1`, `β0` or `β1`, because only the shape is fitted.

**Values from the paper:**

| Quantity | Value | Where |
| --- | --- | --- |
| δ13C of the added carbon (`δ′i`) | −28‰, representing remineralized organic carbon | p. 5463, Fig. 1B |
| Drop in carbonate δ13C at Meishan, China | about 7‰ over about 100 kyr, "first slowly, and subsequently rapidly" | p. 5462 |
| Peak extinction | about 252.28 million years ago, dates resolved within ±0.08 Myr | Fig. 1 |
| Most species lost within | 20,000 years | p. 5462 |
| Time scale `τ` | 100 kyr | Fig. 2 |
| Largest `M` reached | about 0.3–0.4 (DIC grew by 30–40%) | Figs. 1B, 2A |
| Growth law near the end | `M ∝ 1/(tc − t)`, slope −1 on log–log axes | Fig. 2C |
| Organic carbon required | 7,000–14,000 Gt C | p. 5464 |
| Nickel at Meishan | at least 2× higher before the δ13C spike than after, up to 7× just before the sharp drop | p. 5466, Fig. 4 |
| Age of the acetoclastic *Methanosarcina* ancestor | 240 ± 41 million years | Fig. 3 |
| Energy cost of the new pathway | 1 ATP per acetate, compared with 2 for the older pathway | p. 5464 |

## What it does

The simulator tracks the ocean's store of dissolved carbon and its δ13C over
time, solving the model's equations step by step. It runs as a web app.

- **Carbon sources:** volcanic carbon added at a steady rate, and a microbial
  source that follows Rothman's model (Eq. 5, below), where nickel controls how
  quickly the microbes speed up.
- **Carbon sink:** carbon removed by burial at a rate proportional to how much
  is in the ocean.
- **Controls and output:** users turn each source on or off and adjust its size
  and timing, then see plots of carbon amount, growth rate and δ13C over time.

## Progress

| Step | Status |
| --- | --- |
| 1. One ocean carbon reservoir with a steady volcanic source and burial | Done |
| 2. Automated checks (exact solution, time step, growth slows) | Done |
| 3. Carbon isotopes (δ13C) | Done for volcanic carbon: `simulate` tracks δ13C, checked by hand, and plotted in the app |
| 4. Microbial source (Rothman's Eq. 5) | Done: simulated, checked against exact solutions, and plotted in the app. Nickel comes in step 7. |
| 5. Compare volcanoes alone, microbes alone, and both | Done: `simulate_ocean` feeds both sources into one ocean, and the app compares the three |
| 6. Plots and web app | Done: sliders and plots for every step, live on the web |
| 7. Nickel → microbe → carbon chain | Done: nickel sets `β1`, and the app sweeps nickel from 1× to 7× |

## The model

**Volcanoes and burial:**

```
dM/dt = F − kb·M
```

| Symbol | Meaning |
| --- | --- |
| `M` | carbon in the ocean |
| `Mi` | carbon in the ocean at the start (t = 0) |
| `F` | rate at which volcanoes add carbon |
| `kb` | burial rate constant (fraction of ocean carbon buried per unit time) |

**Microbe (Rothman's Eq. 5):**

```
dA/dt = a0 + a1·A + a2·A²      a0 = β0·k0,  a1 = β1·k0 + β0·k1,  a2 = β1·k1
```

| Symbol | Meaning |
| --- | --- |
| `A` | total methane the microbes have produced |
| `Ai` | methane at the start (t = 0) |
| `β0`, `β1` | each microbe's starting metabolic rate, and how fast it speeds up as `A` grows (Eq. 4) |
| `k0`, `k1` | the starting population, and how much the population grows per unit of methane (Eq. 2). These are Rothman's and have nothing to do with the burial constant `kb`. |

**Both together (step 5):** the ocean gets carbon from three places and loses
it to burial:

```
dM/dt = F_background + F + c·dA/dt − kb·M
```

| Symbol | Meaning |
| --- | --- |
| `F_background` | a steady input at the ocean's starting δ13C (rivers and weathering). The app sets it to `kb·Mi`, which holds the ocean steady when nothing else happens, so the sources are measured against a calm ocean. |
| `c` | ocean carbon added per unit of methane. Rothman's `M ∝ A`: the methane is oxidized to CO2, which enters the ocean at −28‰. |
| `A_max` | methane at which the burst ends. Eq. 5 blows up to infinity, which can't really happen, so the microbes stop once `A` reaches `A_max`. |

Each source is mixed in with `mix` at its own δ13C: the background at the
starting δ13C, volcanoes at −5‰, microbes at −28‰ (or −60‰ to compare).

**Nickel (step 7):**

```
β1 = s·(nickel − 1)
```

Nickel is measured relative to background (1×), and only nickel above
background speeds the microbes up, with sensitivity `s`. Background nickel gives
`β1 = 0` and plain exponential growth.

**Assumptions that are this project's, not Rothman's:** the background input,
the `A_max` cut-off, the value of `c`, and the nickel rule above. Units are
arbitrary: like Rothman's argument, the model is about the shape of the curves.

## Results

With the app's default settings (`Mi = 1`, `kb = 0.1`, volcanic `F = 0.5`,
`c = 0.005`, nickel 3×):

| Scenario | Peak ocean carbon | Largest δ13C drop |
| --- | --- | --- |
| Volcanoes alone | 6.0 (6× the start) | 4.17‰ |
| Microbes alone | about 1.4 (37% above the start) | 7.63‰ |
| Both | about 6.3 | 5.58‰ |

- **Volcanoes can't make the 7‰ drop, however much carbon they add.** The ocean's
  δ13C is an amount-weighted average, so it can never be lighter than its
  lightest source (−5‰).
- **A microbial burst can, with far less carbon.** Adding 30–40% to the ocean
  at −28‰ gives a drop of about 7‰. This matches Rothman et al., who find ocean
  carbon grew by 30–40% and δ13C fell by about 7‰.
- **Both together give a smaller drop than microbes alone.** The large volcanic
  input enlarges the ocean, which dilutes the microbes' light carbon.
- **Nickel sets the timing.** At background nickel the burst takes about 240 time
  units. At 2× it comes at about 57, at 3× at 38, and at 7× at 19. The 2–7×
  nickel seen at Meishan is enough to trigger a burst many times sooner.

## Files

| File | What it does |
| --- | --- |
| `carbon.py` | The model. `findrate` gives dM/dt (with burial constant `kb`), `simulate` steps the model forward with Euler's method and returns the times, the carbon, and the ocean's δ13C (volcanic carbon added at −5‰ by default; burial removes carbon at the ocean's own δ13C, so it leaves δ13C unchanged), and `exact_solution` gives the exact answer for checking. `mix` gives the δ13C of two batches of carbon combined, as an amount-weighted average. For the microbe, `microbe_coefficients` turns `β0`, `β1`, `k0`, `k1` into `a0`, `a1`, `a2`, `microbe_rate` gives dA/dt (Eq. 5), `simulate_microbe` steps it forward with Euler's method and stops once `A` passes `A_max` (the blow-up), and `exact_microbe_constant_beta` gives the exact exponential answer when `β1 = 0`. `simulate_ocean` (step 5) runs the background, volcanoes and microbes together and returns the times, carbon, δ13C and methane. `beta1_from_nickel` (step 7) turns a nickel level into `β1`, `burst_time` gives when methane reaches `A_max`, and `nickel_sweep` gives the burst time for a list of nickel levels. |
| `main.py` | Runs one example and prints the exact and simulated carbon at t = 10. |
| `app.py` | The web app. Sliders set `Mi`, `kb`, `F`, the run length and the time step, a checkbox turns volcanoes off, and plots show carbon (simulated and exact), its growth rate, and its δ13C over time. A second set of sliders sets the microbe's `Ai`, `β0`, `k0`, `k1`, `c`, `A_max` and δ13C (−28‰ or −60‰), and nickel sliders set `β1`. Plots show the methane produced (with the blow-up time `tc` and, when `β1 = 0`, the exact exponential), the three scenarios' carbon and δ13C side by side with their largest δ13C drops, and the burst time across nickel levels. A "Reset all settings" button at the top of the sidebar puts every slider back to its default. At the top, a short introduction and two expandable sections explain the science (δ13C, Rothman's argument, nickel) and what each slider does to the graphs. The same slider descriptions appear as "?" tooltips in the sidebar, and a "Try this" box under each set of charts suggests what to change. |
| `requirements.txt` | Python packages the app needs (Streamlit). |
| `test_carbon.py` | Checks. `test_matches_exact_solution` fails if any step of `simulate` is more than 0.001 from `exact_solution`. `test_halving_dt` fails if halving the time step changes the final carbon by 0.001 or more. `test_growth_slows` fails unless, with a steady source, carbon rises at every step and each increase is smaller than the last. `test_mix_by_hand` fails unless adding 10% carbon at −28‰ to an ocean at 0‰ gives −2.8/1.1, about −2.55‰. `test_microbe_matches_exponential` fails if, with `β1 = 0`, the microbe is ever more than 0.1% from the exact exponential. `test_microbe_blows_up_like_eq6` keeps only the `A²` term, whose exact answer is `A = 1/(1/Ai − a2·t)`; it fails unless the simulation is within 0.1% of that at half and 80% of the way to `tc`, and blows up within 0.1 of `tc`. `test_microbe_speeds_up` fails unless, with `β1 > 0`, every step's increase is bigger than the last. `test_ocean_without_microbes_matches_simulate` fails unless `simulate_ocean` with no microbes gives the same carbon and δ13C as `simulate`. `test_microbe_carbon_reaches_ocean` fails unless, with no volcanoes or burial, the carbon added is exactly `c·A` and the δ13C is what `mix` gives by hand. `test_background_holds_ocean_steady` fails if a calm ocean drifts. `test_only_microbes_pass_volcanic_d13C` fails unless volcanoes alone stay at or above −5‰ and microbes go below it. `test_background_nickel_gives_no_speed_up` fails unless nickel at or below 1× gives `β1 = 0`. `test_more_nickel_bursts_sooner` fails unless each step up in nickel, from 1× to 7×, brings the burst sooner. |

## Running it

Requires Python 3.9 or later.

### The web app

The app needs Streamlit. From the repository root, set it up once:

```
python3 -m venv .venv
.venv/bin/pip install -r project/requirements.txt
```

Then start the app:

```
.venv/bin/streamlit run project/app.py
```

It opens in your browser at http://localhost:8501.

### Without the app

`main.py` and the checks need no extra packages. From the repository root:

```
python3 project/main.py
```

With `Mi = 1.0`, `F = 0.5`, `kb = 0.1` and `dt = 0.01`, it prints the exact
carbon at t = 10, then the simulated value:

```
3.5284822353142307
3.5292183009161437
```

To run the checks:

```
python3 project/test_carbon.py
```

## How it is checked

The main check reproduces the core of Rothman's argument. A steady volcanic
source should make ocean carbon grow more and more slowly. Only a source that is
itself growing, like a spreading microbe, can make carbon grow faster and
faster. With a steady input `F` and burial at rate `kb`, the model has an exact
solution that the simulation must match:

```
M(t) = F/kb + (Mi − F/kb)·e^(−kb·t)
```

The current simulation matches it to within 0.001 at every step with
`dt = 0.01`.

Further checks:

1. **Isotope mixing by hand:** adding carbon equal to 10% of the ocean's store
   at δ13C = −28‰ (remineralized organic carbon, as in Rothman et al.) to an
   ocean at 0‰ gives −280/110, about −2.5‰.
2. **Microbial growth, constant rate:** with `β1 = 0`, Eq. 5 becomes
   `dA/dt = a0 + a1·A`, which has an exact exponential solution,
   `A = (Ai + a0/a1)·e^(a1·t) − a0/a1`. The simulation matches it to within
   0.08%.
3. **Microbial growth, speeding up:** with `β1 > 0`, the simulation must blow
   up near `tc` like Eq. 6, `A ≈ 1/(a2·(tc − t))`, and each step's increase must
   be larger than the last. This mirrors the volcano check, where each increase
   is smaller. With only the `A²` term, Eq. 6 is exact, and the simulation
   blows up at t = 10.01 against a predicted `tc` of 10. Removing the `A²` term
   from the code makes this check fail.
4. **Numerical accuracy:** halving the time step should barely change the
   results. This already holds: making `dt` ten times smaller makes the error
   ten times smaller, as expected for Euler's method.
5. **Connecting the sources:** with the microbes switched off, `simulate_ocean`
   must match `simulate` (it does, to 10⁻¹³). With no volcanoes or burial, every
   unit of methane must add exactly `c` units of carbon at −28‰.
6. **The volcanic limit:** volcanoes alone must never take the ocean below −5‰,
   and microbes must.
7. **Nickel:** background nickel must give `β1 = 0`, and more nickel must
   always bring the burst sooner.

Breaking the code on purpose (dropping the `A²` term, adding microbial carbon
at −5‰, or ignoring nickel) makes the matching checks fail.

## Limits and future work

- Nickel is held at a constant level. Modelling how quickly volcanism delivers
  it, by letting nickel rise over time, would answer "delivered how quickly".
- The volcanic source is steady. Pulsed eruptions are not modelled.
- `c`, `A_max`, `s` and the units are not fitted to real data. Like Rothman's
  argument, the model is about the shape of the curves, not the amounts.

## Changes from the proposal

After reading Rothman et al. in full, two parts of the original proposal were
changed to follow the paper:

1. **Microbial growth uses Rothman's Eq. 5 instead of logistic growth.**
   Logistic growth speeds up and then levels off, so it cannot produce the
   faster-than-exponential growth the rock record shows. It would leave the
   microbe looking like another slowing source, much like the volcano. Eq. 5
   speeds up until it blows up at `tc`, which is what the record shows, and it
   gives exact results (Eqs. 5 and 6) to check the simulation against.
2. **The added carbon is −28‰, not −60‰.** −60‰ is typical of methane itself,
   but in Rothman's scenario all the methane is oxidized back to CO2. Carbon is
   conserved through that chain, so the added carbon carries the δ13C of the
   organic matter it came from, about −28‰. This changes how much carbon is
   needed for the 7‰ drop, but barely changes the shape of `M(t)`. The app
   offers both values for comparison.
