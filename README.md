# A Threshold Model for Arrhenius Dissociation and Idealized Heating Demand

**A reproducible student computational study**

**Authors:** Chinemerem David Kalu and Demilade Taiwo

**Contributions:** Chinemerem David Kalu originated the central idea and shaped the main research question. Demilade Taiwo contributed substantially to the technical work, including organizing and packaging the project and its outputs for presentation.

This project uses a published first-order kinetic expression for the gas-phase dissociation of dinitrogen pentoxide (N₂O₅) to explore a practical question: how can temperature be chosen to meet a reaction-performance target while limiting idealized heating demand?

It is a transparent modeling exercise. It does **not** report new laboratory measurements, a real reactor design, or a new chemical discovery.

## Main result

For a modeled 10-minute isothermal hold and a chosen minimum conversion target of 90%, the simulation selects the **lowest temperature in the source range** that meets the target: approximately **342.41 K (69.26 °C)**. The predicted parent-N₂O₅ dissociation is about 90.014%. Under the explicitly assumed sensible-heating scenario, the ideal heat input is about **1.328 kJ per mole of representative process mixture**.

The result is a threshold selection for this model and its assumptions, not a sophisticated optimization or a recommended operating condition for handling N₂O₅. N₂O₅ is hazardous; no laboratory operation is proposed.

## Question and method

The project asks:

> How can mathematical modeling and Python be used to identify reaction conditions that balance chemical reaction performance with energy consumption?

The source rate law is first order in N₂O₅ for the listed conditions, so the fraction dissociated after time `t` is modeled as:

```
X(T,t) = 1 - exp(-k(T)t)
k(T) = A exp(-Ea/(RT))
Q = n Cp (T - T0)
```

The model requires `X ≥ 0.90` after 600 s and stays within the source's 338–396 K range. Since the simplified `Q` increases linearly with temperature, minimizing `Q` is equivalent to finding the lowest feasible temperature. The analytical threshold is 342.404264 K; the 0.01 K grid selects 342.41 K, 0.005736 K above it.

## Source and scope

Kinetic parameters are from the [NIST Chemical Kinetics Database entry](https://kinetics.nist.gov/kinetics/Detail?id=1951JOH/TAO2948:1), which lists `A = 2.05 × 10¹³ s⁻¹`, `Ea = 103099 J mol⁻¹`, first-order kinetics, the reaction `N₂O₅ → NO₂ + NO₃`, a nitrogen bath gas, pressure 1.01 bar, and the temperature range 338–396 K. The database cites Johnston and Tao (1951).

The heat capacity (`30 J mol⁻¹ K⁻¹`), one-mole scenario amount, starting temperature (`298.15 K`), 10-minute hold, and 90% target are modeling choices, not values measured in that kinetics study. The heat figure is only a monotonically increasing proxy; it is not a realistic process-energy estimate. Pressure-dependent fall-off, reversibility, reaction enthalpy, heat losses, downstream chemistry, and product selectivity are not modeled. Other NIST records describe different ranges and rate expressions, so they are discussed in the report but not mixed into this calculation.

## Reproducibility implementation

The `src/model.py` file is a **reconstruction** from the equations, source parameters, assumptions, and prior output tables because the original script was absent from the branch when reviewed. It is not claimed to be the original historical implementation. The current tests check numerical consistency and file generation; they do not independently validate the chosen kinetic model or its physical assumptions.

## Test the model

Run the unit and regression tests with:

```bash
python -m unittest discover -s tests -v
```

A GitHub Actions workflow runs the model, checks the analytical benchmark and selected outputs, and verifies that the generated CSV files match the committed tables.

## Reproduce the outputs

The program uses only the Python standard library. From the repository root, run:

```bash
python src/model.py
```

It writes:

- `data/temperature_sweep.csv` — rate constant, conversion, and idealized heat across the allowed temperature range.
- `data/sensitivity_scenarios.csv` — effects of changing target conversion and reaction time.
- `data/heat_capacity_sensitivity.csv` — effect of assumed heat capacity on heat input.
- `data/selected_scenario.csv` — selected condition and key assumptions.
- `data/analytical_threshold.csv` — closed-form threshold and difference from the grid result.
- `data/kinetic_parameter_stress_test.csv` — illustrative deterministic A/Ea perturbations (not uncertainty intervals).
- `figures/conversion_vs_temperature.svg` — modeled conversion against temperature.
- `figures/heating_energy_vs_temperature.svg` — idealized sensible heat against temperature.
- `figures/rate_constant_vs_temperature.svg` — Arrhenius rate constant against temperature.

### Implementation note

The `src/model.py` file was added as a **reconstruction** from the documented equations, source parameters, assumptions, and existing output tables because the previous repository version did not contain the model script. It is not claimed to be the original historical implementation. The script regenerates the CSV tables and SVG figures from those stated assumptions; review and validate it before relying on the results.

## Repository map

```text
data/       source parameters and generated tables
figures/    generated SVG plots
report.md   research-style report
src/        simulation and optimization code
```

## Files to read

- Start with [`report.md`](report.md) for the full study.
- See [`simple_explanation.md`](simple_explanation.md) for a plain-language explanation and defense guide.
- See [`data/kinetic_parameters.csv`](data/kinetic_parameters.csv) for the distinction between source values and assumptions.

## Scientific scope

The main contribution is a reproducible teaching example with a closed-form threshold check and transparent sensitivity scenarios, not new kinetics or a new chemical discovery. The chosen NIST record is a direct-measurement first-order expression for 338–396 K in N₂ at 1.01 bar. Related literature treats N₂O₅ dissociation as a bath-gas-mediated unimolecular reaction with pressure-dependent fall-off; see the sources in `report.md`. The selected data record does not provide standard errors for its Arrhenius parameters, so the ±10% change in A and ±1% change in Ea are explicitly illustrative stress tests, not confidence intervals.

## Academic integrity

This repository includes AI-assisted drafting and coding. Before using any part in an application, class, competition, or publication, the student should run the program, check every result, revise the writing in their own voice, understand the methods and limitations, and follow the receiving institution's rules for acknowledging AI assistance. Do not describe the simulation as an experiment performed in a laboratory.

## References

1. National Institute of Standards and Technology. *Chemical Kinetics Database*, entry 1951JOH/TAO2948:1. [Kinetic record](https://kinetics.nist.gov/kinetics/Detail?id=1951JOH/TAO2948:1).
2. Johnston, H. S., & Tao, Y.-S. (1951). “Thermal decomposition of nitrogen pentoxide at high temperature.” *Journal of the American Chemical Society*, 73, 2948–2949. [doi:10.1021/ja01150a518](https://doi.org/10.1021/ja01150a518).
