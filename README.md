# Dead Sea Subsidence: Spatial deformation analysis

A Python based scientific computing project exploring geospatial analysis of synthetic ground deformation data. This simulation is inspired by InSAR based subsidence research along the Dead Sea coastline.

## Scientific Motivation

Ground subsidence along the Dead Sea coastline can be associated with several geological processes, including sediment compaction and sinkhole development. Satellite radar interferometry (InSAR) enables the investigation of surface deformation over time by measuring changes in radar phase.

This project explores the downstream analysis of displacement fields and their spatial relationship to mapped subsidence regions. It uses **synthetic data**, rather than actual satellite observations, to provide a controlled and reproducible environment for developing geospatial analysis techniques.

## Objectives

- Generate georeferenced synthetic line of sight (LOS) displacement data.
- Work with raster and vector geospatial datasets.
- Handle missing measurements and explore spatial noise reduction.
- Extract displacement measurements within defined geographic regions.
- Compute descriptive statistics and visualize spatial deformation patterns.
- Provide a reproducible computational workflow using Python and Bash.

## Methodology

1. **Data generation:** Create a synthetic displacement raster (GeoTIFF) and subsidence polygons (GeoPackage).
2. **Spatial alignment:** Ensure raster and vector datasets use compatible coordinate reference systems (CRS).
3. **Data quality:** Exclude invalid measurements using raster masks. The filtering module provides a normalized Gaussian filter that accounts for missing values.
4. **Spatial analysis:** Extract valid raster measurements within polygons and calculate zonal statistics, including mean, median, standard deviation and minimum displacement.
5. **Visualization:** Display the displacement field and polygon boundaries on a georeferenced map.

The Gaussian filtering approach balances noise suppression against the risk of attenuating small-scale deformation features. Filter parameters should be evaluated against the spatial scale of the phenomena of interest.

## Project Structure

```text
dead_sea_subsidence/
├── generate_data.py    # Synthetic geospatial data generation
├── analyze.py          # Spatial analysis and visualization
├── filters.py          # Spatial noise reduction utilities
├── requirements.txt   # Python dependencies
├── run.sh              # Bash execution script
├── data/               # Input datasets
├── output/             # Generated figures and analysis logs
└── README.md
```

## Installation and Usage:

Clone this repository using its GitHub **Code → HTTPS** URL, then enter the repository directory.

### Linux / Ubuntu / WSL

Python 3 and the `venv` module are required. On Ubuntu, if needed:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip
```

From the project root:

```bash
python3 -m venv .venv-linux
source .venv-linux/bin/activate
python -m pip install -r requirements.txt
bash run.sh
```

The Bash workflow is intended for headless execution, so a graphical desktop is not required to generate the output figure.

### Windows (PowerShell)

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe generate_data.py
.\.venv\Scripts\python.exe analyze.py
```

### Manual Execution

With the appropriate virtual environment active:

```bash
python generate_data.py
python analyze.py
```

## Outputs

The workflow generates synthetic geospatial input files and reports displacement statistics in the terminal. The Bash workflow also saves an analysis log.

- `data/displacement.tif` — synthetic LOS displacement raster
- `data/subsidence.gpkg` — vector subsidence regions
- `output/deformation_map.png` — deformation map with polygon boundaries
- `output/analysis.log` — analysis output from the Bash workflow

## Technologies

| Library / Tool | Purpose |
| --- | --- |
| NumPy | Numerical computation and array operations |
| SciPy | Spatial filtering |
| Rasterio | Georeferenced raster processing |
| GeoPandas / Shapely | Vector geometry and spatial operations |
| Matplotlib | Scientific visualization |
| Bash / Linux | Reproducible execution and automation |

## Scope and Limitations

- All input measurements are synthetic; no actual satellite observations are analyzed.
- LOS displacement is not necessarily equivalent to vertical subsidence.
- This project does not perform raw SAR processing, interferogram generation or phase unwrapping.
- Spatial agreement between displacement measurements and mapped regions does not establish a causal geological relationship.

## Future Development

- Quantitative evaluation of noise reduction using known synthetic ground truth.
- Sensitivity analysis of deformation detection thresholds.
- Spatial overlap metrics and uncertainty analysis.
- Extension to real georeferenced InSAR displacement products and multi-temporal observations.

## Development Context

Developed as a self-directed learning project in scientific programming, geospatial data analysis and remote sensing, with AI-assisted development and learning.
