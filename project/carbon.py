import math

def exact_solution(t: float, Mi: float, F: float, kb: float) -> float:
    return (F / kb) + ((Mi - (F / kb)) * (math.e ** (-1 * kb * t)))


def simulate(Mi: float, F: float, kb: float, t_end: float, dt: float,
             d_i: float = 0.0, d_F: float = -5.0) -> tuple[list[float], list[float], list[float]]:
    M = Mi
    d = d_i
    t = 0.0
    rate = findrate(F, kb, M)
    steps = round(t_end / dt)
    times = [t]
    carbonamounts = [Mi]
    deltas = [d_i]

    for i in range(1, steps + 1):
        t = i * dt
        times.append(t)

        # burial takes carbon out at the ocean's own d13C, so d is unchanged by it
        remaining = M - (kb * M * dt)
        # volcanoes add F*dt of carbon at d_F
        added = F * dt
        if remaining + added > 0:
            d = mix(remaining, d, added, d_F)
        deltas.append(d)

        M += (rate * dt)
        carbonamounts.append(M)
        rate = findrate(F, kb, M)

    return times, carbonamounts, deltas

def findrate(F: float, kb: float, M: float) -> float:
    return F - (kb * M)

def mix(M_ocean: float, d_ocean: float, M_added: float, d_added: float) -> float:
    return ((M_ocean * d_ocean) + (M_added * d_added)) / (M_ocean + M_added)

# ---- Microbial source: Rothman et al. (2014), Eqs. 2-6 ----
# A is the total methane the microbes have made. Eq. 3 (dA/dt = beta*K) with
# Eq. 2 (K = k0 + k1*A) and Eq. 4 (beta = beta0 + beta1*A) multiplies out to
# Eq. 5: dA/dt = a0 + a1*A + a2*A^2.

def microbe_coefficients(beta0: float, beta1: float, k0: float, k1: float) -> tuple[float, float, float]:
    a0 = beta0 * k0
    a1 = (beta1 * k0) + (beta0 * k1)
    a2 = beta1 * k1
    return a0, a1, a2

def microbe_rate(A: float, a0: float, a1: float, a2: float) -> float:
    return a0 + (a1 * A) + (a2 * A * A)

def simulate_microbe(Ai: float, beta0: float, beta1: float, k0: float, k1: float,
                     t_end: float, dt: float, A_max: float = 1e6) -> tuple[list[float], list[float]]:
    a0, a1, a2 = microbe_coefficients(beta0, beta1, k0, k1)
    A = Ai
    steps = round(t_end / dt)
    times = [0.0]
    amounts = [Ai]

    for i in range(1, steps + 1):
        A += microbe_rate(A, a0, a1, a2) * dt
        # with beta1 > 0, A blows up at a finite time tc, so stop before it overflows
        if A > A_max:
            break
        times.append(i * dt)
        amounts.append(A)

    return times, amounts

def exact_microbe_constant_beta(t: float, Ai: float, beta0: float, k0: float, k1: float) -> float:
    # with beta1 = 0, Eq. 5 is dA/dt = a0 + a1*A, which grows exponentially
    a0, a1, _ = microbe_coefficients(beta0, 0.0, k0, k1)
    if a1 == 0:
        return Ai + (a0 * t)
    return ((Ai + (a0 / a1)) * (math.e ** (a1 * t))) - (a0 / a1)


# ---- Step 5: volcanoes and microbes feeding the same ocean ----
# Rothman et al. take the carbon added to the ocean to grow in proportion to the
# methane made (M ∝ A): every unit of methane is oxidized to c units of CO2 that
# enter the ocean at d_microbe (-28 per mil, the organic carbon it came from).
# A blow-up to infinity can't really happen, so the burst ends once A reaches
# A_max (the microbes run out of something). That cut-off is this model's
# assumption, not Rothman's.
# F_background is a steady input at the ocean's starting d13C (rivers and
# weathering). Setting it to kb*Mi holds the ocean steady when nothing else
# happens, so the volcanoes and microbes are measured against a calm ocean.

def simulate_ocean(Mi: float, F: float, kb: float,
                   Ai: float, beta0: float, beta1: float, k0: float, k1: float, c: float,
                   t_end: float, dt: float,
                   d_i: float = 0.0, d_F: float = -5.0, d_microbe: float = -28.0,
                   A_max: float = 100.0, F_background: float = 0.0
                   ) -> tuple[list[float], list[float], list[float], list[float]]:
    a0, a1, a2 = microbe_coefficients(beta0, beta1, k0, k1)
    M = Mi
    d = d_i
    A = Ai
    steps = round(t_end / dt)
    times = [0.0]
    carbonamounts = [Mi]
    deltas = [d_i]
    methane = [Ai]

    for i in range(1, steps + 1):
        # methane made this step, stopping once A reaches A_max
        made = microbe_rate(A, a0, a1, a2) * dt
        if A + made > A_max:
            made = max(A_max - A, 0.0)

        # burial removes carbon at the ocean's own d13C, so d is unchanged by it
        remaining = M - (kb * M * dt)
        background = F_background * dt
        volcanic = F * dt
        microbial = c * made

        # mix in each source one at a time
        if remaining + background > 0:
            d = mix(remaining, d, background, d_i)
        if remaining + background + volcanic > 0:
            d = mix(remaining + background, d, volcanic, d_F)
        if remaining + background + volcanic + microbial > 0:
            d = mix(remaining + background + volcanic, d, microbial, d_microbe)

        M = remaining + background + volcanic + microbial
        A += made

        times.append(i * dt)
        carbonamounts.append(M)
        deltas.append(d)
        methane.append(A)

    return times, carbonamounts, deltas, methane


# ---- Step 7: nickel sets how fast the microbes speed up ----
# Rothman et al. name nickel from Siberian volcanism as the trigger but leave it
# out of their equations. Here nickel is measured relative to background (1x),
# and only nickel above background speeds the microbes up:
#   beta1 = s * (nickel - 1)
# so background nickel gives plain exponential growth (beta1 = 0). Meishan
# shows nickel at 2x to 7x background before the d13C drop.

def beta1_from_nickel(nickel: float, s: float) -> float:
    return s * max(nickel - 1.0, 0.0)

def burst_time(Ai: float, beta0: float, beta1: float, k0: float, k1: float,
               t_end: float, dt: float, A_max: float = 100.0) -> float:
    # the time at which methane reaches A_max, or -1.0 if it doesn't by t_end
    a0, a1, a2 = microbe_coefficients(beta0, beta1, k0, k1)
    A = Ai
    steps = round(t_end / dt)
    for i in range(1, steps + 1):
        A += microbe_rate(A, a0, a1, a2) * dt
        if A >= A_max:
            return i * dt
    return -1.0

def nickel_sweep(levels: list[float], s: float, Ai: float, beta0: float, k0: float, k1: float,
                 t_end: float, dt: float, A_max: float = 100.0) -> list[float]:
    times = []
    for nickel in levels:
        beta1 = beta1_from_nickel(nickel, s)
        times.append(burst_time(Ai, beta0, beta1, k0, k1, t_end, dt, A_max))
    return times
