"""Download daily mean discharge observations from the official FOEN API."""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Iterator
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


API_ENDPOINT = "https://data.bafu.admin.ch/api"
SWISS_TIME_ZONE = ZoneInfo("Europe/Zurich")
DEFAULT_STATION_ID = "2458"
DEFAULT_WINDOW_YEARS = 5

STATION_QUERY = """
query Station($station: String!) {
  water {
    observations {
      stations(where: {no: {_eq: $station}}, limit: 1) {
        no
        name
        siteName
        riverName
        catchmentName
        localX
        localY
        latitude
        longitude
        status
        elevation
        coverageFrom
        coverageTo
      }
    }
  }
}
"""

DAILY_DISCHARGE_QUERY = """
query DailyDischarge($station: String!, $from: AWSDateTime!, $to: AWSDateTime!) {
  water {
    observations {
      data_1day_mean(
        where: {
          station: {no: {_eq: $station}}
          parameterName: {_eq: "Q"}
          timestamp: {_gte: $from, _lt: $to}
        }
        limit: 10000
      ) {
        timestamp
        parameterName
        tsName
        value
        unitSymbol
        releaseState
      }
    }
  }
}
"""


class FoenApiError(RuntimeError):
    """Raised when the FOEN API cannot return the requested observations."""


def _post_graphql(query: str, variables: dict[str, str]) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    request = Request(
        API_ENDPOINT,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "foen-streamflow-teaching/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            payload = json.load(response)
    except HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise FoenApiError(f"FOEN API returned HTTP {exc.code}: {details}") from exc
    except URLError as exc:
        raise FoenApiError(f"Could not reach the FOEN API: {exc.reason}") from exc

    if payload.get("errors"):
        messages = "; ".join(
            str(error.get("message", error)) for error in payload["errors"]
        )
        raise FoenApiError(f"FOEN GraphQL query failed: {messages}")
    if "data" not in payload:
        raise FoenApiError("FOEN API response does not contain a data field.")
    return payload["data"]


def fetch_station_metadata(station_id: str) -> dict:
    station_id = str(station_id).strip()
    data = _post_graphql(STATION_QUERY, {"station": station_id})
    stations = data["water"]["observations"]["stations"]
    if not stations:
        raise FoenApiError(f"FOEN station {station_id!r} was not found.")
    return stations[0]


def _parse_iso_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _iso_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _iter_date_windows(
    start_date: date,
    end_date: date,
    *,
    window_years: int,
) -> Iterator[tuple[date, date]]:
    if window_years < 1:
        raise ValueError("window_years must be at least 1.")
    cursor = start_date
    while cursor <= end_date:
        boundary = date(cursor.year + window_years, 1, 1)
        window_end = min(end_date, boundary - timedelta(days=1))
        yield cursor, window_end
        cursor = window_end + timedelta(days=1)


def _query_window(station_id: str, start_date: date, end_date: date) -> list[dict]:
    # The margin makes local-date filtering robust to CET/CEST conversion.
    query_start = datetime.combine(start_date - timedelta(days=1), time.min, timezone.utc)
    query_end = datetime.combine(end_date + timedelta(days=2), time.min, timezone.utc)
    data = _post_graphql(
        DAILY_DISCHARGE_QUERY,
        {
            "station": station_id,
            "from": _iso_utc(query_start),
            "to": _iso_utc(query_end),
        },
    )
    return data["water"]["observations"]["data_1day_mean"]


def _coverage_date(metadata: dict, field: str) -> date:
    value = metadata.get(field)
    if not value:
        raise FoenApiError(f"Station metadata does not provide {field}.")
    return _parse_iso_datetime(value).astimezone(SWISS_TIME_ZONE).date()


def fetch_daily_discharge(
    station_id: str,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    window_years: int = DEFAULT_WINDOW_YEARS,
) -> tuple[dict, list[dict]]:
    station_id = str(station_id).strip()
    metadata = fetch_station_metadata(station_id)
    start_date = start_date or _coverage_date(metadata, "coverageFrom")
    end_date = end_date or min(date.today(), _coverage_date(metadata, "coverageTo"))
    if start_date > end_date:
        raise ValueError("start_date must be on or before end_date.")

    api_rows: list[dict] = []
    for window_start, window_end in _iter_date_windows(
        start_date,
        end_date,
        window_years=window_years,
    ):
        print(f"Downloading {window_start} to {window_end} ...")
        api_rows.extend(_query_window(station_id, window_start, window_end))

    series_names = sorted(
        {str(row.get("tsName", "")).strip() for row in api_rows if row.get("tsName")}
    )
    if len(series_names) > 1:
        raise FoenApiError(
            f"Station {station_id} exposes multiple daily discharge series: "
            + ", ".join(series_names)
            + ". Select an unambiguous station or extend the downloader with a series filter."
        )

    rows_by_date: dict[str, dict] = {}
    for row in api_rows:
        timestamp_utc = _parse_iso_datetime(row["timestamp"]).astimezone(timezone.utc)
        local_date = timestamp_utc.astimezone(SWISS_TIME_ZONE).date()
        if not start_date <= local_date <= end_date:
            continue
        value = row.get("value")
        if value is None:
            continue
        output_row = {
            "date": local_date.isoformat(),
            "timestamp_utc": timestamp_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "station_id": station_id,
            "river_name": metadata.get("riverName") or "",
            "station_name": metadata.get("name") or "",
            "parameter": row.get("parameterName") or "",
            "series_name": row.get("tsName") or "",
            "discharge_m3_s": float(value),
            "unit": row.get("unitSymbol") or "",
            "release_state": row.get("releaseState") or "",
        }
        previous = rows_by_date.get(output_row["date"])
        if previous is None or str(output_row["release_state"]) > str(
            previous["release_state"]
        ):
            rows_by_date[output_row["date"]] = output_row

    rows = [rows_by_date[key] for key in sorted(rows_by_date)]
    if not rows:
        raise FoenApiError(
            f"No daily discharge observations were returned for station {station_id} "
            f"between {start_date} and {end_date}."
        )
    return metadata, rows


def _safe_station_folder_name(station_id: str, metadata: dict) -> str:
    labels = [station_id, metadata.get("riverName"), metadata.get("name")]
    text = "_".join(str(label).strip() for label in labels if label)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return text or str(station_id).strip()


def save_download(
    station_id: str,
    metadata: dict,
    rows: list[dict],
    *,
    output_dir: Path,
) -> tuple[Path, Path]:
    station_id = str(station_id).strip()
    station_dir = output_dir / _safe_station_folder_name(station_id, metadata)
    station_dir.mkdir(parents=True, exist_ok=True)
    csv_path = station_dir / f"foen_{station_id}_daily_discharge.csv"
    metadata_path = station_dir / f"foen_{station_id}_station_metadata.json"

    fieldnames = list(rows[0])
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    metadata_output = {
        **metadata,
        "api_endpoint": API_ENDPOINT,
        "station_folder": station_dir.name,
        "downloaded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "observation_count": len(rows),
        "first_local_date": rows[0]["date"],
        "last_local_date": rows[-1]["date"],
    }
    metadata_path.write_text(
        json.dumps(metadata_output, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return csv_path, metadata_path


def download_foen_daily_discharge(
    station_id: str = DEFAULT_STATION_ID,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    output_dir: Path | str | None = None,
    window_years: int = DEFAULT_WINDOW_YEARS,
) -> tuple[Path, Path]:
    repository_root = Path(__file__).resolve().parents[1]
    output_dir = Path(output_dir) if output_dir else repository_root / "data" / "raw"
    metadata, rows = fetch_daily_discharge(
        station_id,
        start_date=start_date,
        end_date=end_date,
        window_years=window_years,
    )
    paths = save_download(station_id, metadata, rows, output_dir=output_dir)
    print(f"Saved {len(rows):,} daily observations.")
    print(f"CSV: {paths[0]}")
    print(f"Metadata: {paths[1]}")
    return paths


def _parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _parse_args() -> argparse.Namespace:
    repository_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="Download FOEN daily mean discharge observations."
    )
    parser.add_argument("--station", default=DEFAULT_STATION_ID)
    parser.add_argument("--start", help="First Swiss local date (YYYY-MM-DD).")
    parser.add_argument("--end", help="Last Swiss local date, inclusive (YYYY-MM-DD).")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=repository_root / "data" / "raw",
        help="Parent directory in which a station-specific subfolder is created.",
    )
    parser.add_argument("--window-years", type=int, default=DEFAULT_WINDOW_YEARS)
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    download_foen_daily_discharge(
        args.station,
        start_date=_parse_date(args.start),
        end_date=_parse_date(args.end),
        output_dir=args.output_dir,
        window_years=args.window_years,
    )


if __name__ == "__main__":
    main()

