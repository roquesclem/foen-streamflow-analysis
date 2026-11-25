# Hydrological time-series analysis with FOEN data

This teaching repository introduces hydrological time-series analysis using
daily discharge observations from the Swiss Federal Office for the
Environment (FOEN). The worked example is **station 2458, Seyon at Valangin**.

The first notebook downloads observations directly from the official FOEN
Open Data API. The second combines the discharge record with a catchment
GeoPackage produced by the companion catchment-delineation exercise. Students
can reuse both notebooks for another FOEN catchment by changing the station
number and input-folder paths.

## Learning objectives

After completing the two notebooks, students should be able to:

- identify a FOEN gauging station and its data-coverage period;
- explain the difference between an API query and a downloaded data file;
- request daily mean discharge for a selected station and period;
- distinguish UTC timestamps from Swiss local calendar dates;
- retain FOEN release-state information rather than discarding data quality;
- identify missing dates and duplicate observations; and
- save a reproducible raw-data table for later analysis;
- verify record completeness and catchment metadata before calculating indices;
- convert discharge to catchment-normalized runoff depth;
- construct and interpret a flow-duration curve and seasonal climatology; and
- calculate a fixed $Q_{347}$ threshold and the occurrence of low-flow days.

Later notebooks can build on this foundation to analyse recession events,
drainage timescales and temporal trends.

## Worked example

- FOEN station number: `2458`
- river: Seyon
- station: Valangin
- official discharge availability: 1980 to present
- official catchment area: approximately `112 km2`

Station information is available from the
[FOEN hydrological portal](https://www.hydrodaten.admin.ch/en/seen-und-fluesse/stationen-und-daten/2458).

## Use on EPFL Noto

1. Clone the GitHub repository in JupyterLab.
2. Open `notebooks/01_download_foen_discharge.ipynb` and run it from top to
   bottom.
3. Open `notebooks/02_hydrological_analysis.ipynb`.
4. Set `STATION_DATA_DIR` to the folder created by Notebook 1.
5. Set `CATCHMENT_DIR` to the output folder created by the companion
   catchment-delineation repository, then run Notebook 2 from top to bottom.
6. For an assigned catchment, replace station-specific paths and the optional
   verified reference area.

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

Open either notebook and select the kernel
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
scripts/
  download_foen_discharge.py
outputs/                             # generated tables and figures; not tracked
requirements.txt
```

For the worked example, Notebook 2 expects the catchment output folder to
contain `seyon_project.gpkg`. Its required layers are `watershed`, `streams`,
`outlet_original` and `outlet_snapped`. The notebook reads these existing
layers and does not repeat DEM processing or watershed delineation.

## Data source and acknowledgement

Hydrological observations are obtained from the FOEN Open Data platform:

- dataset documentation: <https://data.bafu.admin.ch/en/dataproduct-water-observations>
- GraphQL endpoint: <https://data.bafu.admin.ch/api>

The observations remain FOEN data. The API reports release states for each
value; these are retained in the downloaded CSV. Consult the FOEN portal for
the applicable terms, station documentation and quality information.

