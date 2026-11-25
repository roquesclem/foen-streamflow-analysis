# Instructor notes

## Scope of the first notebook

`01_download_foen_discharge.ipynb` deliberately stops after acquisition,
metadata inspection, completeness checks and a raw-series plot. Hydrological
indices should be introduced only after students have established what was
downloaded and whether the record is suitable for analysis.

## Expected Seyon result

For FOEN station `2458`, a download beginning on `1980-01-01` produced 17,126
daily observations through `2026-11-20` when tested on 21 November 2026. There
were no duplicate or missing calendar dates. This count will increase as FOEN
publishes new observations, so it should not be used as a fixed assertion in
student work.

The API station metadata reports coverage beginning in 1979, whereas the
station portal reports discharge availability from 1980. The notebook
therefore starts the worked example on `1980-01-01`.

## Scope of the second notebook

`02_hydrological_analysis.ipynb` validates and joins the station discharge
record with the GeoPackage exported by the catchment-delineation exercise. It
then introduces data completeness, specific discharge, flow-duration curves,
seasonal climatology and low-flow occurrence using a fixed $Q_{347}$ threshold.
The stream network is clipped to the watershed before stream length and
drainage density are calculated.

For the Seyon example, the delineated area is about `100.2 km2`, compared with
the `112 km2` reference area entered in the notebook. This difference is a
useful teaching prompt: outlet snapping, DEM resolution, boundary definitions
and the provenance of the reference area all require evaluation before a
catchment-normalized hydrological quantity is interpreted.

The worked example defines the station threshold as the mean of annual
$Q_{347}$ values from complete years before 2000. This makes the threshold
fixed when annual days below it are compared. The reference end year is an
explicit teaching parameter, not a universal hydrological convention.

## Assigning other stations

- Give each group a four-digit FOEN station number.
- Prefer active river stations with a sufficiently long daily discharge
  record.
- Check that `riverName`, `name`, coordinates and coverage match the intended
  catchment before analysing the CSV.
- Some stations may expose more than one daily discharge series. The downloader
  stops with an explicit error in that case rather than silently choosing one.
- Catchment area is not consistently populated in the current API metadata.
  Obtain area from the preceding catchment-delineation exercise or verified
  station documentation before computing specific discharge.

## Discussion points

- Why are API requests partitioned even though daily data are relatively small?
- Why is the original UTC timestamp retained after local-date conversion?
- What do FOEN release states imply for the reproducibility of recent results?
- Why should missing dates remain missing rather than be filled with zero?
- How might station relocation or rating-curve changes affect a long record?

## Planned continuation

Suggested later notebooks are:

1. recession-event identification and drainage-timescale estimation; and
2. temporal trends and uncertainty.

