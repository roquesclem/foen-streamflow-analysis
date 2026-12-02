# Hydrological time-series analysis with FOEN data

This teaching repository introduces hydrological time-series analysis using
daily discharge observations from the Swiss Federal Office for the
Environment (FOEN). The worked example is **station 2458, Seyon at Valangin**.

[Notebook 1: Download daily discharge](notebooks/01_download_foen_discharge.ipynb)
downloads observations from the FOEN Open Data API and ends with a linear plot
of the last 40 calendar days in the downloaded record. Use it to compare daily
means against the FOEN station page for the same dates.

[Notebook 2: Analyse the catchment record](notebooks/02_hydrological_analysis.ipynb)
combines the downloaded observations with the GeoPackage from the companion
catchment-delineation exercise. It does not rerun the delineation. Students can
reuse the workflow for another FOEN station by changing the station number
and input paths. The two exercise cells cover runoff depth and pooled
$Q_{347}$.

[Notebook 3: Analyse one recession](notebooks/03_recession_analysis.ipynb)
uses only the discharge CSV from Notebook 1. Select a year and a recession
window, plot unsmoothed daily differences and Kirchner bin means in
recession space, and manually adjust a linearized Boussinesq model.

## Learning objectives

After completing the notebooks, students should be able to:

- identify a FOEN gauging station and its data-coverage period;
- explain the difference between an API query and a downloaded data file;
- request daily mean discharge for a selected station and period;
- distinguish UTC timestamps from Swiss local calendar dates;
- retain FOEN release-state information rather than discarding data quality;
- identify missing dates and duplicate observations;
- save a reproducible raw-data table for later analysis;
- verify record completeness and catchment metadata before calculating indices;
- convert discharge to catchment-normalized runoff depth;
- calculate and interpret mean monthly discharge;
- compare a selected year, including a partial year, with the daily seasonal climatology;
- construct a flow-duration curve over the full record;
- estimate $Q_{347}$ from the pooled daily record; and
- evaluate a hand-tuned drainage timescale for a single recession.

Temporal trend estimation is outside the scope of these notebooks.

## Analysis settings

- `HIGHLIGHT_YEAR` selects the year overlaid on the long-term daily runoff
  climatology. The notebook shows the available data even if the year is
  incomplete, leaving missing dates blank.
- The monthly discharge means use only fully observed calendar years.
  The coverage check uses `MIN_COMPLETE_DAYS` (365 by default). The
  introductory flow-duration curve uses all available days.

The student version of Notebook 2 saves figures under
`outputs/<station_folder>/figures/`, including the monthly discharge means
and the introductory flow-duration curve.

In Notebook 3, set `STATION_DATA_DIR` and `YEAR`, then choose the inclusive
`EVENT_START` and `EVENT_END` dates. Change `TAU_DAYS` and `Q0_M3_S` and rerun
the model cell to compare trial values. The model figure, daily-pair table
and Kirchner bin statistics are saved under `outputs/<station_folder>/recession/`.

## Worked example

- FOEN station number: `2458`
- river: Seyon
- station: Valangin
- official discharge availability: 1980 to present
- official catchment area: approximately `112 km2`

Station information is available from the
[FOEN hydrological portal](https://www.hydrodaten.admin.ch/en/seen-und-fluesse/stationen-und-daten/2458).

## Use on EPFL Noto

1. Clone `catchment-delineation` and `foen-streamflow-analysis` side by side
   in the same folder in JupyterLab, usually your home directory.
2. In `catchment-delineation`, run the delineation notebook. For Seyon,
   confirm it creates `catchment-delineation/outputs/seyon/seyon_project.gpkg`.
3. In `foen-streamflow-analysis`, run `notebooks/01_download_foen_discharge.ipynb`.
4. Open `notebooks/02_hydrological_analysis.ipynb` in the same repository.
   For Seyon it finds the sibling delineation automatically. The input cell
   prints the paths it uses.
5. For another catchment, set `CATCHMENT_FOLDER` to the folder created under
   `catchment-delineation/outputs/` and `STATION_DATA_DIR` to the station
   folder from Notebook 1. Adjust the optional reference area as needed.
6. Open `notebooks/03_recession_analysis.ipynb` and set the station folder and
   recession dates. It can also be run directly after Notebook 1.

The expected layout after running the delineation and download notebooks is:

```text
~/
|-- catchment-delineation/
|   \-- outputs/seyon/seyon_project.gpkg
\-- foen-streamflow-analysis/
    |-- data/raw/2458_Seyon_Valangin/
    \-- notebooks/02_hydrological_analysis.ipynb
```

If you cloned the delineation repository elsewhere, edit `CATCHMENT_REPO_DIR`
in Notebook 2 to point to the folder containing its `outputs/` directory.

The downloader itself uses only Python's standard library. Notebook 2 also
uses `pandas`, `NumPy`, `Matplotlib` and `GeoPandas`.

## Run locally

Use Python 3.10 or newer. A dedicated virtual environment is recommended so
that this exercise remains independent of other Python projects.

First clone or download the repository, then open a terminal in its directory.

### Windows with PowerShell

```powershell
cd C:\path\to\foen-streamflow-analysis

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt jupyterlab ipykernel

python -m ipykernel install --user `
  --name foen-streamflow-analysis `
  --display-name "Python (FOEN streamflow)"

jupyter lab
```

If `py -3.11` is unavailable but a recent Python version is installed, use
`python -m venv .venv` instead.

### macOS or Linux

```bash
cd /path/to/foen-streamflow-analysis

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt jupyterlab ipykernel

python -m ipykernel install --user \
  --name foen-streamflow-analysis \
  --display-name "Python (FOEN streamflow)"

jupyter lab
```

Open a notebook and select the kernel
**Python (FOEN streamflow)**. In VS Code, the same environment can be selected
directly from `.venv/Scripts/python.exe` on Windows or `.venv/bin/python` on
macOS and Linux.

When returning to the project later, reactivate the environment before
starting Jupyter:

```powershell
# Windows
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS or Linux
source .venv/bin/activate
```

## Command-line download

From the repository root:

```bash
python scripts/download_foen_discharge.py --station 2458 --start 1980-01-01
```

To download another station:

```bash
python scripts/download_foen_discharge.py --station STATION_NUMBER
```

When dates are omitted, the downloader uses the coverage period reported by
the FOEN station metadata. Requests are divided into five-year windows to stay
well below the API limit of 10,000 rows per query.

## Repository contents

```text
data/
  README.md
  raw/
    2458_Seyon_Valangin/            # one generated folder per station
notebooks/
  01_download_foen_discharge.ipynb
  02_hydrological_analysis.ipynb
  03_recession_analysis.ipynb
scripts/
  download_foen_discharge.py
outputs/                             # generated tables and figures; not tracked
requirements.txt
```

For the worked example, Notebook 2 expects the catchment output folder to
contain `seyon_project.gpkg`. The same sibling layout works locally; if the
repositories are not side by side, set `CATCHMENT_REPO_DIR` in the input cell.
The required GeoPackage layers are `watershed`, `streams`,
`outlet_original` and `outlet_snapped`. The notebook reads these existing
layers and does not repeat DEM processing or watershed delineation.

## Data source and acknowledgement

Hydrological observations are obtained from the FOEN Open Data platform:

- dataset documentation: <https://data.bafu.admin.ch/en/dataproduct-water-observations>
- GraphQL endpoint: <https://data.bafu.admin.ch/api>

The observations remain FOEN data. The API reports release states for each
value; these are retained in the downloaded CSV. Consult the FOEN portal for
the applicable terms, station documentation and quality information.

