# HydratEx: Gas Hydrate Phase Equilibrium Simulator

**HydratEx** is an open-source command-line framework for simulating gas hydrate phase equilibria. It implements the **van der Waals–Platteeuw (vdW-P)** statistical thermodynamic formalism to predict hydrate dissociation conditions across configurable equations of state and activity coefficient models.

## Features

- **Equilibrium modes (`sim` & `sweep`):** Run single-point equilibrium calculations or temperature sweeps across operating ranges.
- **Configurable thermodynamic backends:** Cubic equations of state (`pr`, `pt`) paired with aqueous activity coefficient models (`ideal`, `uniquac`).
- **Performance caching:** Langmuir constant caching to accelerate repeated thermodynamic evaluations.
- **Structured exports:** Clean terminal tables alongside CSV and JSON file outputs.

## Installation

Clone the repository and install the core package:

```bash
git clone [https://github.com/Harshal-Dongre/HydratEx.git](https://github.com/Harshal-Dongre/HydratEx.git)
cd HydratEx
pip install .
```

For local development with editable source installs and optional development dependencies:

```bash
pip install -e ".[dev]"
```

## Usage

### Point Simulation

Calculate equilibrium pressure at a target temperature (`point`):

```bash
hydratex point CH4 --temp 280
```

### Sweep Simulation

Evaluate equilibrium conditions across a temperature range (`sweep`):

```bash
hydratex sweep C2H6 --low 275 --high 280 --step 1.0
```

### Command-Line Reference

| Flag / Command | Short | Description |
| :--- | :--- | :--- |
| `point` / `sweep` | - | Simulation mode (single point vs. range sweep) |
| `--temp` | `-T` | Target temperature (K). Required for `point`. |
| `--low` / `--high` | `-L` / `-H` | Temperature bounds for `sweep`. |
| `--step` | `-S` | Temperature step size (K). Default: `1.0`. |
| `--eos` | `-E` | Equation of State model (see table below). |
| `--acm` | `-A` | Activity Coefficient model (see table below). |
| `--save_files` | `-sf` | Save intermediate and output files to disk. |
| `--verbose` | `-v` | Enable detailed logging output. |

### Equation of State (EOS) Models

| Code | Name | Usage Recommendation |
| :--- | :--- | :--- |
| `pr` | Peng-Robinson | Widely used baseline for high-pressure gas-phase calculations. |
| `pt` | Patel-Teja | Useful alternative for compressibility and cage occupancy estimates in hydrate systems. |

### Activity Coefficient (ACM) Models

| Code | Name | Usage Recommendation |
| :--- | :--- | :--- |
| `ideal` | Ideal Solution | Baseline model for low-solubility or near-ideal aqueous behavior. |
| `uniquac` | UNIQUAC | Recommended for systems with appreciable aqueous-phase non-idealities or mixed components. |

## Development Status & Roadmap

`HydratEx` is an active open-source CLI simulator focused on pure-guest gas hydrate phase equilibrium calculations.

### In Progress & Near-Term Roadmap

- Streamlit web interface for interactive workflow management
- Validation and benchmarking against published experimental data and reference tools (such as CSMGem)
- Parameter estimation routines
- Temperature-search routines alongside pressure search

### Longer-Term Extensions

- Mixed guest hydrate systems
- Single-salt and thermodynamic inhibitor support
- Hydrate structure transitions (`sI` to `sII` and `sH` structures)
- Additional thermodynamic property backends (`thermo`, `CoolProp`, `GERG`)

## Contributing

Contributions and bug reports are welcome. Please open an issue with a minimal reproducible example (guest species, `T`, `P`, and chosen EOS/ACM models).
Contributions and bug reports are welcome. Please open an issue with a minimal reproducible example (guest species, `T`, `P`, and chosen EOS/ACM models) and follow `CONTRIBUTING.md`.

## License

Licensed under the [MIT License](LICENSE).

## References & Related Work

- van der Waals, J. H., & Platteeuw, J. C. (1959). Clathrate solutions. *Advances in Chemical Physics*, 2, 1–57.
- Peng, D.-Y., & Robinson, D. B. (1976). A new two-constant equation of state. *Industrial & Engineering Chemistry Fundamentals*, 15(1), 59–64.
- Patel, N. C., & Teja, A. S. (1982). A new cubic equation of state for fluids and fluid mixtures. *Chemical Engineering Science*, 37(3), 463–473.
- Abrams, D. S., & Prausnitz, J. M. (1975). Statistical thermodynamics of liquid mixtures: A new expression for the excess Gibbs energy of partly or completely miscible systems. *AIChE Journal*, 21(1), 116–128.
- Dongre, H. J., Deshmukh, A., & Jana, A. K. (2022). A thermodynamic framework to identify apposite refrigerant former for hydrate-based applications. *Scientific Reports*, 12(1), 16688.
- Dongre, H. J., & Jana, A. K. (2023). Proposing crystallographic theory to deparameterize hydrate phase description: Physical insights and validation. *Industrial & Engineering Chemistry Research*, 62(51), 22081-22092.
