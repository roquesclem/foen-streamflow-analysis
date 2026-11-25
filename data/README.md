# Downloaded teaching data

The notebook and command-line script create one subfolder per station under
`data/raw/`. Folder names combine the station number, river and station name,
so records from several catchments can be kept without collisions. Generated
files are ignored by Git because they can be reproduced from the official API.

For station `2458`, the expected structure is:

```text
data/raw/2458_Seyon_Valangin/
  foen_2458_daily_discharge.csv
  foen_2458_station_metadata.json
```

## CSV fields

| Field | Meaning |
|---|---|
| `date` | Swiss local calendar date associated with the daily observation |
| `timestamp_utc` | Original timestamp supplied by the FOEN API |
| `station_id` | Four-digit FOEN station number |
| `river_name` | River or water-body name from station metadata |
| `station_name` | Station name from station metadata |
| `parameter` | FOEN parameter code; `Q` denotes discharge |
| `series_name` | FOEN time-series name, normally `TagMittel` for daily means |
| `discharge_m3_s` | Daily mean discharge in cubic metres per second |
| `unit` | Unit supplied by the API |
| `release_state` | FOEN data release/validation state |

FOEN release states are documented as `1` provisional, `2` validated and `3`
final or replaced. Students should inspect this field before interpreting
recent observations.

