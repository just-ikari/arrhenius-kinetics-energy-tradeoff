#!/usr/bin/env python3
"""Rebuild this project's tabulated Arrhenius model and SVG figures.

This is a reconstruction from the documented equations, parameter values,
assumptions, and existing output tables; it is not recovered original source.
Uses only the Python standard library. Run: python src/model.py
"""
import csv
import html
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, FIGURES = ROOT / "data", ROOT / "figures"
DATA.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

# Published kinetic parameters listed in NIST record 1951JOH/TAO2948:1.
A, EA, R = 2.05e13, 103099.0, 8.314472
T_MIN, T_MAX = 338.0, 396.0  # K; selected source range
# Illustrative choices, not measured reactor properties.
T0, N_MIXTURE, CP = 298.15, 1.0, 30.0
TIME_S, TARGET = 600.0, 0.90
NAVY, GOLD, RED, GRID, INK = "#24557a", "#aa6e22", "#7b3f3f", "#d9e0e5", "#263746"


def rate(t):
    return A * math.exp(-EA / (R * t))


def conversion(t, seconds):
    return 1.0 - math.exp(-rate(t) * seconds)


def heat(t, cp=CP):
    return N_MIXTURE * cp * (t - T0) / 1000.0


def optimize(target, seconds):
    for i in range(round((T_MAX - T_MIN) / 0.01) + 1):
        t = round(T_MIN + i * 0.01, 2)
        if conversion(t, seconds) >= target:
            return t, "feasible"
    return None, "infeasible_within_source_range"


def csvout(name, headers, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def text(x, y, value, size=12, anchor="middle", color=INK, weight="normal", rotate=None):
    transform = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}"{transform}>'
            f'{html.escape(str(value))}</text>')


def chart(filename, title, ylabel, values, ymin, ymax, yticks, fmt, selected, target=None):
    width, height, left, right, top, bottom = 900, 500, 94, 32, 60, 82
    pw, ph = width - left - right, height - top - bottom
    def xpx(t): return left + (t - T_MIN) / (T_MAX - T_MIN) * pw
    def ypx(v): return top + (ymax - v) / (ymax - ymin) * ph
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">',
             '<rect width="100%" height="100%" fill="white"/>', text(width/2, 30, title, 19, weight="bold")]
    for v in yticks:
        y = ypx(v)
        parts += [f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="{GRID}"/>',
                  text(left-12, y+4, fmt(v), 11, anchor="end")]
    for t in (338, 350, 362, 374, 386, 396):
        x = xpx(t)
        parts += [f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-bottom}" stroke="{GRID}"/>',
                  text(x, height-bottom+23, t, 11)]
    parts += [f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="{INK}" stroke-width="1.5"/>',
              f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="{INK}" stroke-width="1.5"/>']
    pts = " ".join(f'{xpx(t):.2f},{ypx(v):.2f}' for t, v in zip(temps, values))
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{NAVY}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>')
    if target is not None:
        y = ypx(target)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="{GOLD}" stroke-width="1.7" stroke-dasharray="8 6"/>')
    if selected is not None:
        x = xpx(selected)
        parts.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-bottom}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3 5"/>')
        sy_value = conversion(selected, TIME_S) if filename.startswith("conversion") else heat(selected) if filename.startswith("heating") else rate(selected)
        if ymin <= sy_value <= ymax:
            parts.append(f'<circle cx="{x:.1f}" cy="{ypx(sy_value):.1f}" r="5" fill="{RED}" stroke="white" stroke-width="1.5"/>')
    parts += [text(left+pw/2, height-20, "Temperature (K)", 13), text(22, top+ph/2, ylabel, 13, rotate=-90)]
    ly = height-45
    lx = left+12
    parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{NAVY}" stroke-width="2.6"/>')
    parts.append(text(lx+36, ly+4, "Model", 11, anchor="start"))
    if target is not None:
        lx += 175
        parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{GOLD}" stroke-width="1.7" stroke-dasharray="8 6"/>')
        parts.append(text(lx+36, ly+4, "90% target", 11, anchor="start"))
    if selected is not None:
        lx += 140
        parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3 5"/>')
        parts.append(text(lx+36, ly+4, f"Selected: {selected:.2f} K", 11, anchor="start"))
    parts.append("</svg>")
    (FIGURES / filename).write_text("\n".join(parts) + "\n", encoding="utf-8")


def main():
    global temps
    temps = [round(T_MIN + i * 0.1, 1) for i in range(round((T_MAX-T_MIN)/0.1)+1)]
    csvout("temperature_sweep.csv",
           ["temperature_K", "rate_constant_s-1", "conversion_at_600_s", "sensible_heat_kJ_per_mol_scenario"],
           [[f"{t:.1f}", f"{rate(t):.10g}", f"{conversion(t,TIME_S):.10f}", f"{heat(t):.6f}"] for t in temps])
    chosen, status = optimize(TARGET, TIME_S)
    selected_rows = [
        ["source", "NIST entry 1951JOH/TAO2948:1", "N2O5 -> NO2 + NO3; first order; N2 bath gas; 1.01 bar"],
        ["temperature_range", "338-396", "K; selected source range"], ["reaction_time", "600", "s"],
        ["target_conversion", "0.90", "fraction"],
        ["selected_temperature", f"{chosen:.2f}" if chosen is not None else "", "K; lowest grid temperature meeting target"],
        ["selected_conversion", f"{conversion(chosen,TIME_S):.10f}" if chosen is not None else "", "fraction"],
        ["selected_rate_constant", f"{rate(chosen):.10f}" if chosen is not None else "", "s^-1"],
        ["selected_sensible_heat", f"{heat(chosen):.6f}" if chosen is not None else "", "kJ per mol assumed mixture; idealized"],
        ["grid_step", "0.1", "K for temperature sweep"], ["optimization_step", "0.01", "K for minimum-temperature search"], ["status", status, ""]]
    csvout("selected_scenario.csv", ["parameter", "value", "unit_or_note"], selected_rows)
    sensitivity = []
    for target, seconds in [(0.80,600),(0.90,600),(0.95,600),(0.90,300),(0.90,600),(0.90,1200)]:
        t, state = optimize(target, seconds)
        if t is None:
            sensitivity.append([f"{target:.2f}", int(seconds), "", "", "", state])
        else:
            label = "lower_bound_limited" if t == T_MIN and conversion(t,seconds) > target else state
            sensitivity.append([f"{target:.2f}", int(seconds), f"{t:.2f}", f"{conversion(t,seconds):.8f}", f"{heat(t):.6f}", label])
    csvout("sensitivity_scenarios.csv", ["target_conversion", "reaction_time_s", "minimum_temperature_K", "achieved_conversion", "sensible_heat_kJ_per_mol_scenario", "status"], sensitivity)
    csvout("heat_capacity_sensitivity.csv", ["assumed_Cp_J_mol-1_K-1", "selected_temperature_K", "sensible_heat_kJ_per_mol_scenario"],
           [[f"{cp:.1f}", f"{chosen:.2f}", f"{N_MIXTURE*cp*(chosen-T0)/1000:.6f}"] for cp in (20.0,30.0,40.0)] if chosen is not None else [])
    chart("conversion_vs_temperature.svg", "Predicted N₂O₅ dissociation vs temperature", "Predicted dissociation fraction",
          [conversion(t,TIME_S) for t in temps], 0.70, 1.015, [0.70,0.75,0.80,0.85,0.90,0.95,1.00], lambda v:f"{v:.0%}", chosen, TARGET)
    chart("heating_energy_vs_temperature.svg", "Idealized sensible heat vs temperature", "Heat (kJ/mol scenario mixture)",
          [heat(t) for t in temps], 1.0, 3.1, [1.0,1.5,2.0,2.5,3.0], lambda v:f"{v:.1f}", chosen)
    chart("rate_constant_vs_temperature.svg", "Arrhenius rate constant vs temperature", "Rate constant (s⁻¹)",
          [rate(t) for t in temps], 0.0, 0.56, [0.0,0.1,0.2,0.3,0.4,0.5], lambda v:f"{v:.1f}", chosen)
    print(f"Selected temperature: {chosen:.2f} K; conversion: {conversion(chosen,TIME_S):.8f}; idealized heat: {heat(chosen):.6f} kJ/mol scenario mixture")
    print("Wrote data/*.csv and figures/*.svg using only the Python standard library.")


if __name__ == "__main__":
    main()
