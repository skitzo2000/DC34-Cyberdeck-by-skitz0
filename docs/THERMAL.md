# Cooling

The printed chassis is part of the cooling system, not a box around it. Here's the measured
basis for that, because "it runs cooler" is worth nothing without a method.

## What the cooling is worth

Two configurations, same sink, same interface, same load, same trip — **only the chassis
changed**:

| | earlier chassis | deck chassis | Δ |
|---|---|---|---|
| cpub steady state @ fixed power | 58.0 °C | **55.9 °C** | **−2.1** |
| peak die temperature | 60.5 °C | **58.0 °C** | **−2.5** |
| idle cpub | 34.9 °C | **33.7 °C** | **−1.2** |
| **A76 time at max clock** | 93 % | **100 %** | **+7 pts** |
| **A76 throttle events / 300 s** | 9 | **0** | **−9** |
| **A55 mean clock at true max** | 1251 MHz | **1745 MHz** | **+494 MHz (+40 %)** |

The A76s never throttled — 1976 MHz across the whole 300-second window. The A55 throttle floor
went from 416 MHz to 1404 MHz, which means the *throttled* state is now better than the old
average.

## The part that matters if you print a variant

**Airflow is the bottleneck.** Unplug the fan, change nothing else, and it costs **34.5 °C** —
58.0 becomes 92.5.

Worth saying plainly, because an older note in this project's history said airflow didn't
matter, and it was measured honestly: on a 25×25×5 mm taped sink the same test cost **0.1 °C**.
Both results are right. The difference is which resistance dominates. With tape and a gappy
sink, die-to-sink was the limit and the fins never saw enough heat for airflow to matter. With
a 15×15×7 mm sink at 1:1 coverage on a 15×15 die and real contact, that term is gone and
**sink-to-air is what's left**.

So: fit the blower, and don't print a chassis variant that closes off the flow path. If you
redesign the chassis, that's the thing you can most easily break without noticing — it'll look
fine, idle fine, and only show up under sustained load.

## Method, and why there are two protocols

Neither one is sufficient alone, and using only one is how you get a wrong answer.

**Pinned — measures thermal resistance.** Frequency pinned with the `performance` governor and
`scaling_min_freq == scaling_max_freq`. Power in is constant, so steady-state temperature reads
directly as thermal resistance. 120 s idle, 360 s load, 30 s cooldown; steady state is the mean
of the last 60 s.

One gate matters: the cpufreq cooling device outranks `scaling_max_freq`, so **a trip crossing
silently un-pins the run** and you get a number that means nothing. Check the pin held for every
sample before you believe any pinned result.

**Maxhold — measures what you actually get.** Every sample requests the top OPP, so whatever the
frequency trace does below maximum is the cooling device clawing it back.

They answer different questions, and a pinned run *structurally understates* a cooling change:
hold frequency fixed and you hold power fixed, so a real improvement has nowhere to show up
except as a small ΔT. **The same physical change reads as −2.1 °C pinned and +494 MHz at true
max.** Rank configurations with pinned runs; use maxhold to say what the change is worth.

## Caveats, kept because they're the honest part

- **The maxhold baseline started warm** — 57.4 °C vs 36.4 °C entering load. That confound
  favours the new chassis. Control for it by comparing only the second half of the load, where
  both runs are saturated, and the gap *widens* to +574 MHz instead of closing. The warm start
  doesn't explain the result.
- **The thermal interface wasn't re-seated between the two chassis runs**, so a bedding-in
  effect can't be fully separated from the chamber change. The 1.2 °C idle drop argues for the
  chamber — idle power is too low to show an interface change that size — but it isn't isolated.
- **Rise-above-idle is a misleading score here.** Scoring by `steady − idle` credits a worse sink
  for its own idle penalty: the 15×15 idles 7 °C cooler than the sink it replaced at the same
  ambient, and that gap is real cooling, not a warmer room. Score by absolute temperature. The
  chassis comparison above wins on both, so it's unaffected.

## The trip point

Everything above is measured at an **85 °C** thermal trip. The board's default is **60 °C**, and
at 60 °C max clock is unreachable no matter how good the cooling is — zero seconds at max, in a
direct test.

**The default reverts on every boot**, so an unmodified deck throws away the entire gain from the
chassis. Persisting the trip is the highest-value change left in this area and isn't in the image
yet.

## The fan header

The A7S's fan header has a low-side FET that doesn't conduct, so a fan plugged into it runs
full-blast whenever powered and `fan_pwm` means nothing. There's no speed control. Airflow can
only be changed physically.

Worth knowing before you spend an evening writing a fan curve.

## Not measured

Two blind spots no sysfs sensor covers: the **discrete DDR package** and the **PMIC**. If you're
pushing a variant hard, put an IR camera or a thermocouple on those rather than assuming the
on-die sensors speak for them.
