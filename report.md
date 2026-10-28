# A Threshold Model for Arrhenius Dissociation and Idealized Heating Demand

**A source-based computational study of first-order N₂O₅ dissociation**  
**Chinemerem David Kalu and Demilade Taiwo | Student computational study | 28 October 2026**

## Abstract

Chemical reaction rates often rise strongly with temperature, but higher temperatures require more heating. This project demonstrates how a published kinetic expression and a simple energy estimate can be combined to choose a condition that meets a specified performance target without heating more than the model requires. The example is the gas-phase dissociation step N₂O₅ → NO₂ + NO₃. Kinetic parameters were taken from the National Institute of Standards and Technology (NIST) Chemical Kinetics Database: a first-order Arrhenius expression with a pre-exponential factor of 2.05 × 10¹³ s⁻¹ and activation energy of 103099 J mol⁻¹, reported for 338–396 K in nitrogen at 1.01 bar. A first-order batch model predicts the fraction of N₂O₅ dissociated after a fixed 600 s. Idealized sensible heat is estimated using an explicitly assumed heat capacity and starting temperature. The optimization minimizes this heat estimate subject to at least 90% predicted dissociation, a 10-minute reaction time, and the published temperature range. The model selects approximately 342.41 K (69.26 °C), where it predicts 90% dissociation and an idealized heating requirement of 1.33 kJ per mole of assumed process mixture. These are conditional model outputs, not experimental results or a real operating recommendation. The exercise shows how constrained optimization can make a performance–energy trade-off explicit while also exposing the limits of simplified models.

## 1. Introduction

Reaction kinetics describes how quickly reactants are consumed and how reaction rate depends on conditions such as temperature and concentration. In many reactions, raising temperature increases the rate constant. The Arrhenius equation expresses this dependence:

$$k(T)=A\exp\left(-\frac{E_a}{RT}\right),$$

where `k` is the rate constant, `A` is the pre-exponential factor, `Ea` is the activation energy, `R` is the gas constant, and `T` is absolute temperature in kelvin. The exponential dependence means that a moderate temperature increase can cause a large rate change. However, heating material to a higher temperature requires additional energy. In engineering, the fastest condition may therefore not be the most useful condition if the performance target is already met at a lower temperature.

This study uses a compact example to demonstrate the modeling workflow. It does not attempt to develop a new kinetic mechanism, perform a laboratory experiment, or design an industrial reactor. The aim is to show how published kinetics, a clearly stated process target, and a deliberately simplified heat estimate can be connected in a reproducible Python model.

### Research question

**How can mathematical modeling and Python be used to identify reaction conditions that balance chemical reaction performance with energy consumption?**

### Objectives

1. Apply a published Arrhenius expression to calculate rate constants over its reported temperature range.
2. Predict first-order reactant dissociation at a fixed reaction time.
3. Estimate sensible heating demand under explicit, illustrative assumptions.
4. Formulate a constrained optimization that reaches a selected performance target at minimum modeled heating demand.
5. Examine how changing the target, reaction time, or assumed heat capacity changes the result.

## 2. Kinetic source and model

### 2.1 Reaction and kinetic parameters

The selected NIST record describes the first-order reaction step:

$$\mathrm{N_2O_5 \rightarrow NO_2 + NO_3}$$

For this record, NIST gives `A = 2.05 × 10¹³ s⁻¹`, `Ea = 103099 J mol⁻¹`, a nitrogen bath gas, pressure of 1.01 bar, and a temperature range of 338–396 K. The record attributes the parameters to Johnston and Tao (1951). We use the equation as listed by NIST:

$$k(T)=2.05\times10^{13}\exp\left(-\frac{103099}{8.314472T}\right)\;\mathrm{s^{-1}}.$$

The specified source range matters. The simulation does not extrapolate its principal temperature sweep below 338 K or above 396 K. The chosen reaction step is a gas-phase dissociation rate expression under specified conditions; it is not a full model of all chemistry, material handling, or products that may follow.

### Literature context and scope of the chosen rate law

The selected NIST entry reports a first-order rate expression from direct measurements at 1.01 bar in nitrogen over 338–396 K [1, 2]. This should not be mistaken for a universal expression for every pressure and temperature. The dissociation is commonly treated in broader kinetic analyses as a unimolecular process with a bath-gas collision partner, \(\mathrm{N_2O_5 + M \rightleftharpoons NO_2 + NO_3 + M}\); fall-off behavior has been analyzed in the literature [4]. A later NIST record from Cantrell and co-workers lists modified-Arrhenius expressions for 253–323 K with a different bath-gas and pressure context [3]. These records are not directly combined here: their ranges, kinetic expression forms, and experimental/evaluation conditions differ. This study uses the 1951 high-temperature record only within its reported range and makes no claim to resolve pressure dependence.

### 2.2 First-order batch conversion

For a first-order disappearance model at constant temperature,

$$\frac{dC}{dt}=-kC,$$

where `C` is the amount or concentration of N₂O₅. Integrating from the initial condition `C₀` gives `C(t)/C₀ = exp(-kt)`. The fraction of the initial parent compound that has dissociated is therefore

$$X(T,t)=1-\exp[-k(T)t].$$

This model treats the temperature as constant during the selected 600 s hold and the source's listed first-order expression as applicable. `X` describes parent N₂O₅ disappearance in the model; it does not describe product yield, selectivity, or complete reaction-network behavior.

### 2.3 Heating estimate

The model estimates sensible heat with

$$Q=nC_p(T-T_0),$$

where `n` is the assumed amount of process mixture, `Cp` is its assumed molar heat capacity, and `T₀` is its starting temperature. For a transparent demonstration, the scenario uses `n = 1 mol`, `Cp = 30 J mol⁻¹ K⁻¹`, and `T₀ = 298.15 K`. These are illustrative assumptions, not measured properties of N₂O₅, the nitrogen bath gas, or an actual reactor feed. The estimate is ideal sensible heating only. It omits heat losses, heating of vessel internals, reaction enthalpy, phase changes, temperature ramps, and heater inefficiency.

The heat estimate is reported per mole of the assumed representative mixture. It is not reported as energy per mole of N₂O₅ converted, because the scenario amount is not a defined N₂O₅ feed concentration or a full reactor composition.

## 3. Optimization and computational method

Conversion is dimensionless, whereas heat has energy units. Rather than combine these quantities with an arbitrary penalty coefficient, the project uses a constrained formulation:

$$\begin{aligned}
\text{minimize}_{T}\quad & Q(T) \\
\text{subject to}\quad & X(T,600\;\mathrm{s})\ge 0.90,\\
&338\;\mathrm{K}\le T\le396\;\mathrm{K}.
\end{aligned}$$

The performance target of 90% in 10 minutes is a design choice for the exercise, not a target supplied by NIST. The model searches the source temperature interval in 0.01 K increments and selects the lowest temperature that reaches the target. Under the assumed energy equation, `Q` rises monotonically with temperature. Therefore, the minimum-energy feasible temperature is also the lowest temperature satisfying the conversion constraint. If no temperature in the allowed interval meets a chosen target and time, the code reports it as infeasible rather than extrapolating.

The simulation is implemented in `src/model.py` using only Python's standard library. It writes a temperature sweep, sensitivity tables, a selected-scenario summary, an analytical-threshold benchmark, a kinetic-parameter stress test, and three SVG figures. The repository also includes unit/regression tests and a GitHub Actions workflow. The sweep covers 338–396 K in 0.1 K steps. Scenario analyses vary the conversion target (80%, 90%, and 95%), reaction time (5, 10, and 20 minutes), and assumed heat capacity (20, 30, and 40 J mol⁻¹ K⁻¹). Additional deterministic stress tests perturb the published pre-exponential factor by ±10% or the activation energy by ±1%; those perturbations are sensitivity scenarios, not estimates of parameter uncertainty.

### Analytical threshold and numerical verification

The threshold can be found directly rather than by a grid search alone. For a target fraction \(X^*\) and fixed time \(t\), the first-order model requires \(k_{req}=-\ln(1-X^*)/t\). Combining this with the Arrhenius equation gives the continuous threshold

\[T^*=\frac{E_a}{R\ln(A/k_{req})},\]

provided \(A>k_{req}\), and provided the resulting temperature is inside the source range. For the 90% target and 600 s, the analytical threshold is 342.404264 K. The 0.01 K grid returns 342.41 K, only 0.005736 K above the continuous result. This cross-check verifies the grid implementation. Since the heating proxy rises linearly with temperature under constant positive \(nC_p\), minimizing this proxy is mathematically equivalent to finding the lowest feasible temperature. We therefore interpret the result as threshold selection, not as a computationally demanding optimization.

## 4. Results

### 4.1 Temperature and reaction behavior

The rate constant increases nonlinearly over the selected temperature range. For example, the source expression gives approximately 0.00239 s⁻¹ at 338 K and 0.00842 s⁻¹ at 350 K. This increase is consistent with the exponential temperature dependence in the Arrhenius equation. At a 600 s holding time, the model predicts about 76.2% dissociation at 338 K and 99.36% at 350 K. At still higher temperatures, predicted conversion approaches 100% for this time horizon; it cannot exceed 100% in the model.

![Predicted dissociation versus temperature](figures/conversion_vs_temperature.svg)

The plateau at higher temperatures is important. Once the target is met, further increases in temperature yield diminishing gains in the fraction dissociated over the fixed 10-minute interval. Meanwhile, the heating estimate continues to rise.

### 4.2 Minimum-heating condition for the selected target

The lowest searched temperature that reaches at least 90% dissociation in 600 s is **342.41 K**, approximately **69.26 °C**. At this condition, the model predicts a rate constant of roughly **0.003840 s⁻¹** and a dissociation fraction of **0.90014 (90.014%)**. The idealized sensible-heat estimate is **1.3278 kJ per mole of assumed process mixture**.

| Temperature (K) | Rate constant (s⁻¹) | Predicted dissociation after 600 s | Idealized heat (kJ mol⁻¹ scenario mixture) |
|---:|---:|---:|---:|
| 338.0 | 0.00239 | 0.7622 | 1.1955 |
| **342.41 (selected)** | **≈0.003840** | **0.90014** | **1.3278** |
| 350.0 | 0.00842 | 0.9936 | 1.5555 |
| 375.0 | 0.0894 | >0.999999 | 2.3055 |
| 396.0 | 0.516 | >0.999999 | 2.9355 |

![Idealized heating estimate versus temperature](figures/heating_energy_vs_temperature.svg)

The temperature giving the greatest conversion in the modeled range is not the selected condition. It predicts near-complete dissociation in 10 minutes but also requires more modeled heat. The constrained result instead meets the chosen 90% target at the lowest allowed heating level.

### 4.3 Sensitivity to design choices

The result changes when the target or available reaction time changes. At a fixed 10-minute hold, the lowest feasible temperatures are approximately 339.06 K for an 80% target, 342.41 K for a 90% target, and 344.92 K for a 95% target. For a 90% target, shortening the hold to 5 minutes raises the selected temperature to about 349.09 K. Extending the hold to 20 minutes makes the lower source boundary, 338 K, sufficient; this is a boundary-limited answer, not evidence that an even lower temperature would be valid under this source record.

Changing the assumed heat capacity from 20 to 40 J mol⁻¹ K⁻¹ does not change the selected temperature because the temperature is determined by the kinetic target and allowed range. It changes the estimated heat input linearly. This illustrates which assumptions affect the modeled process decision and which affect only the energy estimate.

The data supporting these scenario summaries are included in `data/sensitivity_scenarios.csv` and `data/heat_capacity_sensitivity.csv`.

### 4.4 Sensitivity to kinetic parameters

The selected NIST record does not report standard errors or a covariance matrix for \(A\) and \(E_a\), so a formal confidence interval cannot be justified from this record alone. Instead, the repository includes a deterministic stress test to show how the analytical threshold responds to hypothetical parameter perturbations. A 10% decrease in \(A\) raises the threshold by about 0.999 K, while a 10% increase lowers it by about 0.899 K. A ±1% change in \(E_a\) shifts the threshold by ±3.424 K in this scenario. These values describe mathematical sensitivity only; they are not experimental uncertainties, probability statements, or evidence that the true parameters vary by those amounts. See `data/kinetic_parameter_stress_test.csv`.

## 5. Discussion

This example demonstrates a compact modeling workflow: obtain a traceable kinetic expression, calculate rate constants, predict a time-specific dissociation fraction, and compare the numerical threshold with a closed-form solution. The central result should be understood as a threshold calculation rather than a demanding optimization problem. The calculation also shows why “higher temperature is faster” does not by itself determine a good operating condition. A useful choice depends on what performance is needed and what costs or constraints matter.

The constraint-based framing avoids mixing dimensionless conversion and energy with an arbitrary weighting coefficient. However, because the assumed heat proxy is linear and increasing in temperature, it provides no independent thermochemical evidence: minimizing it is equivalent to selecting the lowest temperature that meets the kinetic target. A real process analysis would need defined feed composition, measured heat capacities, heat-transfer data, reaction enthalpy, equipment constraints, and a safety review.

The numerical result is not a real reactor recommendation. The kinetic expression belongs to a specific gas-phase reaction step and source condition. The energy scenario uses a hypothetical heat capacity and amount; it does not model actual material properties or composition. In addition, a first-order parent-disappearance model cannot predict the full downstream reaction network, product concentrations, selectivity, or hazards. The model assumes a uniform temperature that instantaneously reaches its set point and then remains constant. A real process could require a transient energy balance and a much more detailed kinetic model.

The result is also conditional on the chosen target and holding time. Raising the target increases the threshold temperature; allowing more time lowers it until the lower edge of the source range becomes limiting. The parameter stress test shows that the threshold is more sensitive to the illustrative ±1% activation-energy perturbation than to a ±10% pre-exponential-factor perturbation. Because these perturbations are not data-derived uncertainties, they should not be interpreted as error bars.

## 6. Limitations

1. **Kinetic scope:** one source-reported first-order expression is used within its listed range and bath-gas condition. No independent regression of raw experimental data is performed.
2. **Pressure and mechanism:** pressure-dependent fall-off, reverse association, and the wider reaction network are not modeled. Other records are discussed for context but are not combined with the selected expression.
3. **Model scope:** the equation predicts parent N₂O₅ dissociation under an isothermal first-order approximation, not final-product yield or selectivity.
4. **Energy scope:** the constant-`Cp` sensible-heat calculation is an illustrative proxy. It omits vessel mass, heat losses, heater efficiency, reaction enthalpy, phase behavior, and startup/holding details.
5. **Scenario choices:** the 90% target, 600 s time, initial temperature, mixture amount, and heat capacity are chosen for demonstration, not supplied by the kinetic study.
6. **Parameter uncertainty:** the selected source record does not report parameter standard errors in the record used here. The ±10%/±1% perturbations are deterministic stress tests, not formal uncertainty propagation or confidence bounds.
7. **Safety scope:** no safety analysis is conducted. The output must not be interpreted as instructions or recommendations for handling or processing N₂O₅.

## Author contributions

Chinemerem David Kalu and Demilade Taiwo are listed as co-authors. A role-by-role division of conceptualization, coding, formal analysis, literature review, and writing should be stated by the authors based on their actual contributions; no individual roles are inferred from repository commit history.

## 7. Conclusion

Using the NIST-listed Arrhenius parameters and a first-order batch model, a short Python program can compare predicted dissociation and an idealized heating estimate across temperature. For a chosen 90% dissociation target in a 600 s hold, and restricting the search to 338–396 K, the model's minimum-heating feasible condition is approximately 342.41 K. The result illustrates how an explicit target can turn the question from “What is the fastest condition?” into “What is the least-heating condition that meets the target?”

The conclusion is limited: the model demonstrates a threshold calculation, an analytical check against a numerical grid, and sensitivity to stated scenario choices. It does not establish a real operating temperature or a realistic energy optimum. Because the heat estimate is an assumed constant-heat-capacity proxy, it contributes no independent thermochemical evidence; its numerical value should not be interpreted as the energy needed by an actual feed or reactor. A stronger follow-up would use a validated pressure-dependent kinetic model, documented parameter uncertainty, and measured thermophysical properties before attempting a process-level energy balance. The repository contains tests and a reproducibility workflow so another reader can check the code and outputs.

## References

1. National Institute of Standards and Technology. *Chemical Kinetics Database*, entry 1951JOH/TAO2948:1, “Thermal decomposition of nitrogen pentoxide at high temperature.” [https://kinetics.nist.gov/kinetics/Detail?id=1951JOH/TAO2948:1](https://kinetics.nist.gov/kinetics/Detail?id=1951JOH/TAO2948:1). Accessed October 26, 2026.
2. Johnston, H. S., & Tao, Y.-S. (1951). Thermal decomposition of nitrogen pentoxide at high temperature. *Journal of the American Chemical Society, 73*, 2948–2949. [https://doi.org/10.1021/ja01150a518](https://doi.org/10.1021/ja01150a518).
3. Cantrell, C. A., Shetter, R. E., Calvert, J. G., Tyndall, G. S., & Orlando, J. J. (1993). Measurement of rate coefficients for the unimolecular decomposition of dinitrogen pentoxide. *The Journal of Physical Chemistry, 97*(36), 9141–9148. [https://doi.org/10.1021/j100138a013](https://doi.org/10.1021/j100138a013).
4. Malko, M. W., & Troe, J. (1982). Analysis of the unimolecular reaction N₂O₅ + M ⇌ NO₂ + NO₃ + M. *International Journal of Chemical Kinetics, 14*(4), 399–416. [https://doi.org/10.1002/kin.550140407](https://doi.org/10.1002/kin.550140407).

## Reproducibility note

Run `python src/model.py` from the repository root. The source constants, assumptions, temperature bounds, target, time, search increments, and output-generation code are all visible in `src/model.py` and `data/kinetic_parameters.csv`. AI assistance was used to draft and assemble this project; the student should personally verify the equations and outputs, revise the report in their own voice, and follow the disclosure rules of any school or program receiving it.
