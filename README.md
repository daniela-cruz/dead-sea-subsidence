
# Dead Sea Subsidence — Synthetic Satellite Deformation Analysis

An interactive scientific computing application for geospatial analysis, spatial signal processing, deformation detection, and time-series analysis of synthetic satellite line-of-sight (LOS) displacement data.

Inspired by satellite radar interferometry (InSAR) research along the Dead Sea coastline, the project provides a controlled computational environment for investigating deformation patterns, measurement noise, missing data, and the limitations of spatial filtering.

The application supports both an interactive graphical interface and command-line execution, with a standalone Windows executable that requires no separate Python installation.

## Scientific Motivation

Ground subsidence along the Dead Sea coastline can be associated with geological processes such as sediment compaction and sinkhole development.

Interferometric Synthetic Aperture Radar (InSAR) enables the investigation of surface deformation by measuring changes in radar phase between observations.

This project focuses on the downstream analysis of georeferenced displacement products rather than raw radar processing.

All measurements are synthetic, allowing algorithmic performance to be evaluated against known reference fields under reproducible conditions.

## Application Overview

The graphical interface consists of three scientific analysis modules.

### 1. Spatial Analysis

- Generation of synthetic georeferenced displacement rasters.
- Generation of vector regions of interest.
- Raster and vector coordinate reference system alignment.
- Input data visualization and metadata inspection.
- Handling of missing and invalid measurements.
- Extraction of raster measurements within geographic polygons.
- Calculation of descriptive zonal statistics.
- Visualization of deformation fields and region boundaries.

Supported geospatial formats include GeoTIFF and GeoPackage.

The synthetic spatial datasets use the Israel TM Grid coordinate reference system (EPSG:2039).

![Spatial analysis interface](docs/screenshots/spatial_analysis.png)

*Spatial analysis of synthetic georeferenced LOS displacement data, including region boundaries, descriptive statistics, and dataset metadata.*

### 2. Noise & Filtering

An interactive numerical experiment investigating the trade-off between noise suppression and spatial feature preservation.

The synthetic displacement field contains two localized deformation features with different characteristic spatial scales.

The simulated measurements include additive Gaussian noise and missing observations.

The user can interactively control:

- Gaussian smoothing parameter (sigma).
- Deformation detection threshold.

The application compares filtering performance using:

- Root Mean Square Error (RMSE).
- Estimated displacement at the center of the small-scale feature.
- Intersection over Union (IoU).
- Pixel-level spatial detection classification.

The detection map distinguishes:

- True positives.
- False positives.
- False negatives.
- True negatives.
- Missing measurements.

A contextual scientific help window explains the interpretation of these metrics and classification categories.

![Spatial filtering and detection experiment](docs/screenshots/noise_filtering.png)

*Interactive comparison of synthetic ground truth, noisy measurements, Gaussian-filtered displacement fields, and spatial detection classification.*

### 3. Time-Series Analysis

Analysis of synthetic multi-temporal LOS displacement measurements.

The module provides:

- Interactive coherence-based measurement filtering.
- Exclusion of invalid displacement observations.
- Site-specific linear regression.
- Estimation of displacement rates in mm/day.
- Calculation of regression intercepts and coefficients of determination (R²).
- Visualization of observations and fitted trends.
- Export of numerical results to CSV.

The module demonstrates how measurement quality thresholds can influence estimated deformation rates.

![Time-series analysis interface](docs/screenshots/time_series.png)

*Coherence-based filtering and linear regression of synthetic temporal LOS displacement measurements.*

## Representative Scientific Results

### Spatial Filtering Experiment

The following results were obtained using the reproducible synthetic experiment with a detection threshold of -5 mm.

| Gaussian sigma (pixels) | RMSE (mm) | Small feature center (mm) | IoU |
| ---: | ---: | ---: | ---: |
| 0.0 | 5.013 | -23.000 | 0.123 |
| 0.5 | 3.278 | -22.100 | 0.209 |
| 1.0 | 1.462 | -17.512 | 0.473 |
| 2.0 | 0.903 | -8.695 | 0.480 |
| 3.0 | 0.969 | -4.514 | 0.449 |

Although sigma = 2 minimizes RMSE among the tested parameter values, it also attenuates approximately 65% of the true displacement amplitude of the small-scale feature.

This illustrates an important limitation of spatial smoothing: improved global error metrics do not necessarily imply improved preservation of localized physical phenomena.

The appropriate filtering parameters depend on the scientific objective, the spatial scale of the features of interest, and the characteristics of the measurement noise.

The reference polygons are synthetic regions of interest rather than exact physical boundaries of the simulated deformation fields.

## Scientific Methodology

The computational workflow combines:

1. Synthetic geospatial data generation.
2. Coordinate reference system alignment.
3. Masked raster processing.
4. Normalized Gaussian filtering.
5. Spatial threshold-based detection.
6. Quantitative performance evaluation.
7. Linear regression of temporal displacement measurements.
8. Scientific visualization and numerical result export.

Normalized Gaussian filtering accounts for missing measurements by separately filtering valid measurement values and their corresponding validity weights.

This reduces the influence of missing observations on neighboring valid measurements.

For a detailed mathematical description of the
deformation model, filtering algorithm, detection
metrics, and temporal regression, see:

[Scientific Model and Numerical Methods](docs/scientific_model.md).

## Software Architecture

The application separates scientific computation from graphical presentation and deployment infrastructure.

Scientific modules can be executed independently of the graphical interface.

The GUI uses Tkinter and embedded Matplotlib figures, with reusable components for figure lifecycle management, contextual help, tooltips, and scrollable interface containers.

Resource paths are managed centrally to support both source-code execution and packaged Windows applications.

## Project Structure

```text
dead-sea-subsidence/
|-- main.py
|-- gui.py
|-- paths.py
|-- generate_data.py
|-- data_preview.py
|-- analyze.py
|-- filters.py
|-- detection.py
|-- spatial_experiment.py
|-- timeseries.py
|
|-- gui_tabs/
|   |-- __init__.py
|   |-- base_tab.py
|   |-- spatial_tab.py
|   |-- filter_tab.py
|   |-- timeseries_tab.py
|   |-- help_window.py
|   |-- scrollable_frame.py
|   `-- tooltip.py
|
|-- tests/
|   `-- test_detection.py
|
|-- data/
|   |-- displacement.tif
|   |-- subsidence.gpkg
|   `-- timeseries.csv
|
|-- requirements.txt
|-- requirements-build.txt
|-- build_windows.ps1
|-- run.sh
`-- README.md
```

## Running the Application

### Option 1 — Standalone Windows Executable

A standalone Windows x64 executable can be generated using the included build script.

The packaged application includes the Python runtime and required scientific and geospatial dependencies.

No separate Python installation is required.

Place the executable in a writable local directory and launch it.

The application automatically initializes its required data and output directories.

### Option 2 — Run from Source on Windows

Python 3 is required. The Windows development and packaging workflow was tested using Python 3.13.2.

Clone the repository:

```powershell
git clone https://github.com/daniela-cruz/dead-sea-subsidence.git
cd dead-sea-subsidence
```

Create the virtual environment and install dependencies:

```powershell
python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Launch the graphical application:

```powershell
.\.venv\Scripts\python.exe main.py
```

### Option 3 — Linux / Ubuntu / WSL

Install Python and virtual environment support if necessary:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip
```

Create and activate the virtual environment:

```bash
python3 -m venv .venv-linux
source .venv-linux/bin/activate

python -m pip install -r requirements.txt
```

Run the original spatial analysis workflow:

```bash
bash run.sh
```

The Bash workflow supports headless execution.

For graphical execution, a graphical desktop or compatible display environment and Tkinter support are required.

## Command-Line Scientific Modules

With the appropriate virtual environment active, individual scientific modules can be executed independently.

### Generate synthetic spatial datasets

```bash
python generate_data.py
```

### Perform spatial analysis

```bash
python analyze.py
```

### Run the spatial filtering experiment

```bash
python spatial_experiment.py
```

### Analyze displacement time series

```bash
python timeseries.py --min-coherence 0.5
```

The minimum coherence threshold can be adjusted between 0 and 1.

## Testing

Run the automated unit tests:

```bash
python -m unittest discover -s tests -v
```

The unit tests cover spatial detection classification.

Additional manual integration testing was performed for:

- Scientific module execution.
- Graphical interface behavior.
- Parameter adjustment.
- Figure and window lifecycle management.
- Windows executable generation.
- Packaged geospatial dependency loading.
- Standalone application execution.

## Building the Windows Executable

The repository includes a PowerShell build script supporting both single-file and directory-based distributions.

Install the build dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
```

Build the standalone graphical application:

```powershell
.\build_windows.ps1
```

Build a diagnostic version with a console:

```powershell
.\build_windows.ps1 -Console
```

Build a directory-based distribution:

```powershell
.\build_windows.ps1 -Mode onedir
```

The build script performs dependency validation and unit testing before packaging.

Rasterio and Pyogrio resources are explicitly collected to support the packaged GIS environment.

Build artifacts are generated in the `dist/` directory.

## Generated Outputs

The application generates input datasets and analysis outputs as required.

| File | Description |
| --- | --- |
| `data/displacement.tif` | Synthetic LOS displacement raster |
| `data/subsidence.gpkg` | Synthetic vector regions |
| `output/deformation_map.png` | Spatial deformation visualization |
| `output/filter_comparison.png` | Spatial filtering and detection comparison |
| `output/timeseries_*.png` | Temporal displacement visualization |
| `output/rates_*.csv` | Estimated deformation rates and regression statistics |
| `output/analysis.log` | Bash spatial analysis log |

## Technologies

| Technology | Application |
| --- | --- |
| Python | Scientific application development |
| NumPy | Numerical computation and array operations |
| SciPy | Gaussian filtering and linear regression |
| Pandas | Tabular and temporal data processing |
| Rasterio | Georeferenced raster processing |
| GeoPandas | Vector geospatial analysis |
| Shapely | Geometric operations |
| PyProj / PROJ | Coordinate reference systems |
| Pyogrio / GDAL | Geospatial data input and output |
| Matplotlib | Scientific visualization |
| Tkinter | Interactive graphical interface |
| unittest | Automated unit testing |
| PyInstaller | Windows executable packaging |
| Bash / PowerShell | Execution and build automation |
| Git | Version control |

## Scope and Limitations

- All measurements are synthetic; actual satellite observations are not analyzed.
- LOS displacement is not necessarily equivalent to vertical ground subsidence.
- The application does not perform raw SAR processing, interferogram generation, or phase unwrapping.
- The simulated noise model does not capture all characteristics of real InSAR measurement errors.
- Synthetic reference polygons are not exact physical deformation boundaries.
- Spatial overlap does not establish a causal geological relationship.
- Linear regression assumes a constant displacement rate over the analyzed interval.
- The application is a scientific learning and experimentation tool, not a validated operational monitoring system.

## Future Development

Potential extensions include:

- Integration of real georeferenced InSAR displacement products.
- More realistic spatially correlated noise models.
- Uncertainty estimation for displacement rates.
- Nonlinear temporal deformation models.
- Adaptive and edge-preserving spatial filtering.
- Extended automated scientific and integration testing.

## Development Context

Developed as a self directed scientific programming project combining physics, numerical modeling, geospatial analysis, signal processing, and software engineering.


