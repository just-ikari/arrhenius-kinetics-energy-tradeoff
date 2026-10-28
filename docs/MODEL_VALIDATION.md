# Model validation and interpretation

## What is being validated

This repository is a computational demonstration of a published rate expression. The checks below verify implementation consistency and arithmetic, not the correctness of the scientific assumptions or the safety of any real process.

The selected NIST record is the first-order expression for N₂O₅ → NO₂ + NO₃ from 338–396 K in nitrogen at 1.01 bar, attributed to Johnston and Tao (1951). The parameters are A = 2.05 × 10¹³ s⁻¹ and Ea = 103099 J mol⁻¹. The selected record describes the kinetic data as direct measurements.

## Equations and analytic benchmark

The temperature-dependent rate constant is

`k(T) = A exp[-Ea/(RT)]`

and the first-order disappearance fraction after time `t` is

`X(T,t) = 1 - exp[-k(T)t]`.

For a chosen target `X*`, the required rate constant is

`k_req = -ln(1-X*)/t`.

Solving the Arrhenius expression for the temperature at which the target is met gives

`T* = Ea / [R ln(A/k_req)]`.

This continuous threshold is meaningful only when `A > k_req` and the calculated temperature falls within 338–396 K. For the base case (`X*=0.90`, `t=600 s`), the threshold is 342.4042641927 K. The numerical grid with 0.01 K steps chooses 342.41 K; the difference is 0.0057358073 K. The selected grid point predicts X = 0.9001396281.

## Deterministic stress tests

The repository perturbs A by ±10% and Ea by ±1%, one parameter at a time. The selected NIST record does not provide standard errors or covariance information for A and Ea in the record used here. Therefore these values are **not** a statistical uncertainty analysis, a confidence interval, or a claim about the likely error in the published measurements. They are reproducible input-sensitivity scenarios to show how the threshold formula responds to parameter changes.

## Energy interpretation

The heat proxy `Q = n Cp (T-T0)` uses `n=1 mol`, `Cp=30 J mol⁻¹ K⁻¹`, and `T0=298.15 K` as illustrative choices. It excludes vessel heat capacity, heat loss, heater efficiency, reaction enthalpy, phase changes, and dynamic heating. Because `Q` is assumed to increase linearly with temperature, minimizing Q is equivalent to finding the lowest temperature that meets the conversion target. The model does **not** produce a real process-energy optimum.

## Literature scope

Other published evaluations treat N₂O₅ dissociation as a bath-gas-mediated unimolecular process and analyze pressure-dependent fall-off. For example, Malko and Troe (1982) analyzed `N₂O₅ + M ⇌ NO₂ + NO₃ + M`. Cantrell et al. (1993) reported rate-coefficient work over 253–323 K and listed multiple rate-expression forms. Those data are not merged with the selected 338–396 K first-order record because the range, expression form, and conditions do not match directly. A pressure-dependent model and independent validation are beyond the scope of this repository.

## Running checks

```bash
python src/model.py
python -m unittest discover -s tests -v
```

Tests cover rate constants quoted by the NIST record, the closed-form threshold, numerical-grid behavior, the illustrative heat values, deterministic CSV regeneration, and SVG well-formedness. These checks can detect implementation regressions; they do not validate the physical adequacy of the assumptions.

## References

1. NIST Chemical Kinetics Database, entry 1951JOH/TAO2948:1, [Thermal decomposition of nitrogen pentoxide at high temperature](https://kinetics.nist.gov/kinetics/Detail?id=1951JOH%2FTAO2948%3A1).
2. Johnston, H. S., & Tao, Y.-S. (1951). Thermal decomposition of nitrogen pentoxide at high temperature. *Journal of the American Chemical Society, 73*, 2948–2949. [https://doi.org/10.1021/ja01150a518](https://doi.org/10.1021/ja01150a518).
3. Cantrell, C. A., Shetter, R. E., Calvert, J. G., Tyndall, G. S., & Orlando, J. J. (1993). Measurement of rate coefficients for the unimolecular decomposition of dinitrogen pentoxide. *The Journal of Physical Chemistry, 97*(36), 9141–9148. [https://doi.org/10.1021/j100138a013](https://doi.org/10.1021/j100138a013).
4. Malko, M. W., & Troe, J. (1982). Analysis of the unimolecular reaction N₂O₅ + M ⇌ NO₂ + NO₃ + M. *International Journal of Chemical Kinetics, 14*(4), 399–416. [https://doi.org/10.1002/kin.550140407](https://doi.org/10.1002/kin.550140407).
