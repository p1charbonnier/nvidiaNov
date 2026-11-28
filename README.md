# OpenUSD and NVIDIA PhysX cable validation

Open `usd_cable_validation_physics.ipynb` for the interactive lesson. The prior notebook, USD files and validation report were unavailable. This project ships a separate six-cable teaching fixture. Its requirements and findings belong to that fixture.

## Standalone Jupyter on Windows

Extract the project folder to `C:\Users\pierr\nvidiaNov`. In Command Prompt, with Python 3.12 installed:

```cmd
cd /d "%USERPROFILE%\nvidiaNov"
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install jupyterlab numpy matplotlib usd-core
.venv\Scripts\python.exe -m jupyterlab
```

Open the notebook, then use **Kernel → Restart Kernel and Run All Cells**. The notebook writes the scenario stages, USD validation layers, plots and comparison CSV to `physics_output`. Open `installation_A.usda`, `installation_B.usda` or `installation_C.usda` in a USD viewer with that directory layout intact.

To use recovered source files, set `INPUT_ROOT` in section 4 and map its prim paths and attributes. The adapter expects axis-aligned wall and tray cubes, one linear BasisCurves route per cable, and explicit scalar diameter and clearance values in metres. It reads the composed stage's units and up axis. Other schemas or routing conventions need an adapter. Choose the wall displacement and detour for your recovered geometry, and use a separate output folder from the recovered files.

## Optional NVIDIA PhysX run

Use an Isaac Sim installation with the bundled Kit PhysX scene-query extension and a supported NVIDIA machine. Run the companion from Isaac Sim's bundled Python launcher, passing the full manifest path. For a Windows standalone installation, from the Isaac Sim directory:

```cmd
python.bat "%USERPROFILE%\nvidiaNov\run_physx_queries.py" "%USERPROFILE%\nvidiaNov\physics_output\physx_cases.json"
```

On Linux, use `./python.sh` with the equivalent absolute paths. The companion checks for the Kit query API and requires six successful calibration verdicts before saving its report. Restart and run all notebook cells to import a report matching the current manifest. Standalone `usd-core` supports schema authoring. Actual PhysX execution requires the separate runtime.

## Standalone results

| Scenario | P1 clearance | P2 clearance | Verdict |
| --- | ---: | ---: | --- |
| A · reference | 470 mm | 280 mm | P2 pre-existing failure |
| B · wall moved | 250 mm | 60 mm | P1 newly fails, P2 still fails |
| C · P1 rerouted | 317 mm | 60 mm | P1 clears, P2 still fails |

P1 requires 270 mm and P2 requires 290 mm. The correction also checks tray containment and cable-to-cable physical interference. See `physics_output/scenario_comparison.csv` for all six cables and three scenarios. The companion was syntax-checked only. NVIDIA PhysX was unavailable in the validation environment.
