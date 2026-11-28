# OpenUSD and NVIDIA PhysX cable validation

Open `usd_cable_validation_physics.ipynb` for the interactive lesson. The prior notebook, USD files and validation report were unavailable. This project ships a separate six-cable teaching fixture. Its requirements and findings belong to that fixture.

## Standalone Jupyter on Windows with VS Code

Open the cloned repository folder in VS Code. With 64-bit Python 3.13 installed, open a PowerShell terminal in that folder and run:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install ipykernel numpy matplotlib usd-core
```

The first command should show Python 3.13.x. If it selects another installed version, use `py -3.13 -m venv .venv` to create the environment. If `.venv` already uses a different Python version, use a fresh folder such as `.venv313` and substitute that name in the install command and kernel selection.

Install the VS Code **Python** and **Jupyter** extensions. Open `usd_cable_validation_physics.ipynb`, choose **Select Kernel**, and select `.venv\Scripts\python.exe`. Then choose **Run All**. The notebook writes the scenario stages, USD validation layers, plots and comparison CSV to `physics_output`. Open `installation_A.usda`, `installation_B.usda` or `installation_C.usda` in a USD viewer with that directory layout intact.

To use recovered source files, set `INPUT_ROOT` in section 4 and map its prim paths and attributes. The adapter expects axis-aligned wall and tray cubes, one linear BasisCurves route per cable, and explicit scalar diameter and clearance values in metres. It reads the composed stage's units and up axis. Other schemas or routing conventions need an adapter. Choose the wall displacement and detour for your recovered geometry, and use a separate output folder from the recovered files.

## Optional NVIDIA PhysX run

Use an Isaac Sim installation with the bundled Kit PhysX scene-query extension and a supported NVIDIA machine. Run the companion from Isaac Sim's bundled Python launcher, passing the full manifest path. For a Windows standalone installation, run the following in PowerShell from the Isaac Sim directory. Set the project path to your clone before running it.

```powershell
$project = Join-Path $HOME 'VSCode\nvidiaNov'
.\python.bat (Join-Path $project 'run_physx_queries.py') (Join-Path $project 'physics_output\physx_cases.json')
```

On Linux, use `./python.sh` with the equivalent absolute paths. The companion checks for the Kit query API and requires six successful calibration verdicts before saving its report. Restart and run all notebook cells to import a report matching the current manifest. Standalone `usd-core` supports schema authoring. Actual PhysX execution requires the separate runtime.

## Standalone results

| Scenario | P1 clearance | P2 clearance | Verdict |
| --- | ---: | ---: | --- |
| A · reference | 470 mm | 280 mm | P2 pre-existing failure |
| B · wall moved | 250 mm | 60 mm | P1 newly fails, P2 still fails |
| C · P1 rerouted | 317 mm | 60 mm | P1 clears, P2 still fails |

P1 requires 270 mm and P2 requires 290 mm. The correction also checks tray containment and cable-to-cable physical interference. See `physics_output/scenario_comparison.csv` for all six cables and three scenarios. The companion was syntax-checked only. NVIDIA PhysX was unavailable in the validation environment.
