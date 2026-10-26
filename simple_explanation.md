# Explain the project simply

## The idea in one sentence

Heating usually makes a reaction happen faster, but heating also uses energy, so this project uses equations and code to find the lowest temperature that reaches a chosen reaction target.

## What reaction did the model use?

The example is the gas-phase dissociation step:

$$\mathrm{N_2O_5 \rightarrow NO_2 + NO_3}$$

NIST lists a first-order rate expression for this step under a particular nitrogen-gas pressure condition and between 338 K and 396 K. We use those published parameters. We did not perform this reaction ourselves.

## What does Arrhenius mean?

$$k=Ae^{-E_a/(RT)}$$

- `k` tells us how quickly the modeled reaction step proceeds.
- `A` and `Ea` come from the source.
- `T` must be in Kelvin.
- When `T` goes up, the exponent becomes less negative, so `k` rises. This rise is curved rather than a straight line.

## How did we predict conversion?

For a first-order reaction at a fixed temperature:

$$X=1-e^{-kt}$$

`X` is the fraction of the starting N₂O₅ that has dissociated after time `t`. The model holds temperature constant during the 10-minute reaction period.

## How did we account for energy?

We used a basic heating estimate:

$$Q=nC_p(T-T_0).$$

For this example, we assumed one mole of a representative process mixture, `Cp = 30 J mol⁻¹ K⁻¹`, and a start at `298.15 K`. These are teaching assumptions. They are not measured properties of N₂O₅ or a real reactor. The calculation leaves out heat lost to the surroundings and the energy absorbed or released by the chemical reaction.

## What was optimized?

We chose the lowest temperature from 338–396 K that predicts at least 90% dissociation in 600 seconds. This is a clear way to balance speed and heating: meet the target, then avoid heating higher than needed. Because the simplified heating estimate always rises with temperature, the best feasible choice sits at the target boundary.

The model finds about **342.41 K**, or **69.26 °C**, and predicts about **90.014%** dissociation after 10 minutes. The assumed heating estimate is about **1.328 kJ per mole of representative mixture**.

## What should I say if asked what this proves?

It demonstrates how a published Arrhenius rate law, a first-order conversion model, and a simple energy estimate can be combined in Python to compare temperature choices. It does not prove that this temperature is safe, economical, or optimal in a real chemical plant. A real design would need validated process properties, heat losses, reaction enthalpy, equipment limits, pressure effects, safety analysis, and experimental or plant data.

## Five defense questions

1. **Why use Kelvin?** The Arrhenius equation uses absolute temperature; Celsius does not start at absolute zero.
2. **Why does the rate constant rise when temperature rises?** The term `-Ea/(RT)` becomes less negative as `T` increases, so its exponential becomes larger.
3. **Why not choose the highest temperature?** It gives more conversion in the fixed time, but also requires more sensible heating in the assumed scenario. If the target is already met, extra heating is unnecessary under this objective.
4. **Is 342.41 K a real operating recommendation?** No. It is conditional on a simplified mathematical model, the chosen 90%/10-minute target, and the source's validity range.
5. **What is the biggest limitation?** The energy estimate is only a proxy: it assumes a constant heat capacity and ignores losses, vessel heating, phase changes, and reaction heat.
