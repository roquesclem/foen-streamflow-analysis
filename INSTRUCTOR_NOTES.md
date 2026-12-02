# Instructor notes

## Scope of the first notebook

`01_download_foen_discharge.ipynb` covers acquisition, metadata inspection
and completeness checks. After inspecting the full record, students can
compare the last 40 calendar days with the FOEN station page using a linear
plot of daily means. Hydrological indices are introduced in Notebook 2.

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
then introduces data completeness, specific discharge, monthly mean discharge,
daily seasonal climatology and a full-record flow-duration curve. The stream network is
clipped to the watershed before stream length and drainage density are calculated.

The worksheet leaves the specific discharge and runoff conversion, and a
pooled-record $Q_{347}$ calculation, for students to complete. The local
`notebooks/02_hydrological_analysis_solutions.ipynb` copy contains worked answers
and is ignored by Git. It also retains the full flow-duration comparison,
the fixed reference-period threshold and low-flow analysis in section 9,
and the annual indicators and exports in section 10.

For the Seyon example, the delineated area is about `100.2 km2`, compared with
the `112 km2` reference area entered in the notebook. This difference is a
useful teaching prompt: outlet snapping, DEM resolution, boundary definitions
and the provenance of the reference area all require evaluation before a
catchment-normalized hydrological quantity is interpreted.

In the instructor copy, the reference year defaults to 2000. The split curves compare years
before 2000 with years from 2000 onward. The period-specific flow-duration
curves follow the notebook's minimum-day rule (365 days by default).
The separate monthly discharge calculation requires fully observed calendar
years (365 or 366 days).

The fixed station threshold is the mean of annual $Q_{347}$ values from years
that meet the minimum-day rule before the reference year. If there are none,
the notebook uses all years that meet that rule. The cutoff is a teaching
parameter, not a universal hydrological convention.

## Assigning other stations

- Give each group a four-digit FOEN station number.
- Prefer active river stations with a sufficiently long daily discharge
  record. For a two-period comparison, choose a cutoff with fully observed
  years on both sides.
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

## Scope of the third notebook

`03_recession_analysis.ipynb` uses the Seyon falling limb from 5 to 27 April
2018. Students choose the date bounds and compare the observed recession with
the late-time, linearized Boussinesq case ($b=1$). Rates are one-day finite
differences assigned to the mean discharge of each pair. There is no smoothing,
automated event detection or automatic fit.

Ask students to justify which late-time points guided their hand-tuned $\tau$
and how adjusting $Q_0$ changes the modeled hydrograph without changing the
model line in recession space.
Changing the event bounds is a useful sensitivity exercise. The result is
specific to the selected event and is not a station-wide estimate or a trend.

