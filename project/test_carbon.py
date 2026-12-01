import carbon

def test_matches_exact_solution() -> float:
    Mi, F, kb = 1.0, 0.5, 0.1
    times, carbonamounts, _ = carbon.simulate(Mi, F, kb, 10, 0.01)

    difference = 0.0
    for t, M in zip(times, carbonamounts):
        gap = abs(carbon.exact_solution(t, Mi, F, kb) - M)
        if gap > difference:
            difference = gap

    assert difference < 0.001, f"simulate is off from exact_solution by {difference}"
    return difference

def test_halving_dt() -> float:
    Mi, F, kb = 1.0, 0.5, 0.1
    _, coarse, _ = carbon.simulate(Mi, F, kb, 10, 0.01)
    _, fine, _ = carbon.simulate(Mi, F, kb, 10, 0.005)

    change = abs(coarse[-1] - fine[-1])

    assert change < 0.001, f"halving dt changed the final carbon by {change}"
    return change


def test_growth_slows() -> int:
    Mi, F, kb = 1.0, 0.5, 0.1
    _, carbonamounts, _ = carbon.simulate(Mi, F, kb, 50, 0.01)

    increases = []
    for i in range(1, len(carbonamounts)):
        increases.append(carbonamounts[i] - carbonamounts[i - 1])

    for i in range(1, len(increases)):
        assert increases[i] > 0, f"carbon stopped rising at step {i}"
        assert increases[i] < increases[i - 1], f"growth sped up at step {i}"
    return len(increases)

def test_mix_by_hand() -> float:
    c = carbon.mix(1.0, 0.0, 0.1, -28.0)
    diff = abs(c - (-28 * 0.1 / 1.1))
    assert diff <= 0.001
    return c

def test_microbe_matches_exponential() -> float:
    # beta1 = 0: Eq. 5 becomes dA/dt = a0 + a1*A, which has an exact exponential solution
    Ai, beta0, k0, k1 = 0.0, 0.5, 1.0, 0.2
    times, amounts = carbon.simulate_microbe(Ai, beta0, 0.0, k0, k1, 10, 0.01)

    difference = 0.0
    for t, A in zip(times[1:], amounts[1:]):
        exact = carbon.exact_microbe_constant_beta(t, Ai, beta0, k0, k1)
        gap = abs(A - exact) / exact
        if gap > difference:
            difference = gap

    assert difference < 0.001, f"microbe simulation is off from the exponential by {difference}"
    return difference

def test_microbe_blows_up_like_eq6() -> float:
    # beta0 = k0 = 0 leaves only dA/dt = a2*A^2, whose exact solution is
    # A = 1/(1/Ai - a2*t). It blows up at tc = 1/(a2*Ai), like Rothman's Eq. 6.
    Ai, beta1, k1 = 1.0, 0.1, 1.0
    a2 = beta1 * k1
    tc = 1 / (a2 * Ai)
    dt = 0.001
    times, amounts = carbon.simulate_microbe(Ai, 0.0, beta1, 0.0, k1, 2 * tc, dt)

    for fraction in [0.5, 0.8]:
        i = round(fraction * tc / dt)
        exact = 1 / ((1 / Ai) - (a2 * times[i]))
        gap = abs(amounts[i] - exact) / exact
        assert gap < 0.001, f"at {fraction} of tc the simulation is off by {gap}"

    assert abs(times[-1] - tc) < 0.1, f"blew up at {times[-1]}, expected near tc = {tc}"
    return times[-1]

def test_microbe_speeds_up() -> int:
    # beta1 > 0: each step's increase must be bigger than the last (the opposite of test_growth_slows)
    _, amounts = carbon.simulate_microbe(0.0, 0.1, 0.05, 1.0, 0.1, 50, 0.01)

    increases = []
    for i in range(1, len(amounts)):
        increases.append(amounts[i] - amounts[i - 1])

    for i in range(1, len(increases)):
        assert increases[i] > increases[i - 1], f"microbe growth slowed down at step {i}"
    return len(increases)

def test_ocean_without_microbes_matches_simulate() -> float:
    # with no microbial carbon (c = 0) and no background, simulate_ocean must give the same answer as simulate
    Mi, F, kb = 1.0, 0.5, 0.1
    _, M_old, d_old = carbon.simulate(Mi, F, kb, 10, 0.01)
    _, M_new, d_new, _ = carbon.simulate_ocean(Mi, F, kb, 0.0, 0.1, 0.05, 1.0, 0.1, 0.0, 10, 0.01)

    difference = 0.0
    for i in range(len(M_old)):
        difference = max(difference, abs(M_old[i] - M_new[i]), abs(d_old[i] - d_new[i]))

    assert difference < 1e-9, f"simulate_ocean differs from simulate by {difference}"
    return difference

def test_microbe_carbon_reaches_ocean() -> float:
    # no volcanoes, no burial: every unit of methane must add exactly c units of carbon at -28 per mil (M ∝ A)
    Mi, c = 1.0, 0.005
    _, M, d, A = carbon.simulate_ocean(Mi, 0.0, 0.0, 0.0, 0.1, 0.05, 1.0, 0.1, c, 60, 0.01)

    for i in range(len(M)):
        gap = abs((M[i] - Mi) - c * A[i])
        assert gap < 1e-9, f"carbon added at step {i} is off from c*A by {gap}"

    expected = carbon.mix(Mi, 0.0, c * A[-1], -28.0)
    assert abs(d[-1] - expected) < 1e-9, f"final d13C {d[-1]} should be {expected}"
    return d[-1]

def test_background_holds_ocean_steady() -> float:
    # with only a background input of kb*Mi at the starting d13C, nothing should change
    Mi, kb = 1.0, 0.1
    _, M, d, _ = carbon.simulate_ocean(Mi, 0.0, kb, 0.0, 0.1, 0.05, 1.0, 0.1, 0.0, 50, 0.01,
                                       F_background=kb * Mi)
    change = max(max(abs(x - Mi) for x in M), max(abs(x) for x in d))
    assert change < 1e-9, f"a calm ocean drifted by {change}"
    return change

def test_only_microbes_pass_volcanic_d13C() -> tuple[float, float]:
    # an amount-weighted average can't be lighter than its lightest source, so volcanoes
    # (-5 per mil) can never pull the ocean below -5. Microbial carbon (-28) can.
    Mi, kb = 1.0, 0.1
    _, _, d_volc, _ = carbon.simulate_ocean(Mi, 2.0, kb, 0.0, 0.1, 0.05, 1.0, 0.1, 0.0, 100, 0.01,
                                            F_background=kb * Mi)
    _, _, d_micro, _ = carbon.simulate_ocean(Mi, 0.0, kb, 0.0, 0.1, 0.05, 1.0, 0.1, 0.005, 100, 0.01,
                                             F_background=kb * Mi)
    assert min(d_volc) >= -5.0, f"volcanoes alone reached {min(d_volc)}"
    assert min(d_micro) < -5.0, f"microbes only reached {min(d_micro)}"
    return min(d_volc), min(d_micro)

def test_background_nickel_gives_no_speed_up() -> float:
    # nickel at or below background (1x) leaves beta1 = 0, so growth is plain exponential
    for nickel in [0.0, 0.5, 1.0]:
        assert carbon.beta1_from_nickel(nickel, 0.025) == 0.0, f"nickel {nickel} gave beta1 > 0"
    return carbon.beta1_from_nickel(3.0, 0.025)

def test_more_nickel_bursts_sooner() -> list[float]:
    # more nickel means a larger beta1, so the burst must come sooner every time
    levels = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    times = carbon.nickel_sweep(levels, 0.025, 0.0, 0.1, 1.0, 0.1, 300, 0.01)

    for i in range(len(times)):
        assert times[i] > 0, f"no burst at nickel {levels[i]}"
    for i in range(1, len(times)):
        assert times[i] < times[i - 1], f"nickel {levels[i]} burst later than {levels[i - 1]}"
    return times

if __name__ == "__main__":
    biggest = test_matches_exact_solution()
    print(f"passed: largest difference is {biggest}")

    change = test_halving_dt()
    print(f"passed: halving dt changed the final carbon by {change}")

    steps = test_growth_slows()
    print(f"passed: growth slowed down at every one of {steps} steps")

    mixed = test_mix_by_hand()
    print(f"passed: mixing gives {mixed} per mil")

    gap = test_microbe_matches_exponential()
    print(f"passed: with beta1 = 0 the microbe matches the exponential to within {gap}")

    tc = test_microbe_blows_up_like_eq6()
    print(f"passed: with only the A^2 term the microbe blows up at t = {tc}, like Eq. 6")

    steps = test_microbe_speeds_up()
    print(f"passed: microbe growth sped up at every one of {steps} steps")

    diff = test_ocean_without_microbes_matches_simulate()
    print(f"passed: with no microbes, simulate_ocean matches simulate to within {diff}")

    d = test_microbe_carbon_reaches_ocean()
    print(f"passed: microbial carbon reaches the ocean exactly (final d13C {d:.3f} per mil)")

    drift = test_background_holds_ocean_steady()
    print(f"passed: a calm ocean stays steady (drift {drift})")

    lowest_volc, lowest_micro = test_only_microbes_pass_volcanic_d13C()
    print(f"passed: volcanoes alone bottom out at {lowest_volc:.2f}, microbes reach {lowest_micro:.2f} per mil")

    beta1 = test_background_nickel_gives_no_speed_up()
    print(f"passed: background nickel gives beta1 = 0 (3x nickel gives {beta1})")

    bursts = test_more_nickel_bursts_sooner()
    print(f"passed: burst times fall as nickel rises: {[round(t, 1) for t in bursts]}")
