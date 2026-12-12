import os
import json
from datetime import datetime, timedelta

import requests
import pandas as pd

BASE = "https://ccmc.gsfc.nasa.gov/DONKI-API/get"
CHUNK_DAYS = 30
HEADERS = {"User-Agent": "solar-storm-observatory (educational project)"}


def fetch_events(event_type, start, end):
    """Ek chhoti date range ka data laata hai."""
    r = requests.get(
        f"{BASE}/{event_type}",
        params={"startDate": start, "endDate": end},
        headers=HEADERS,
        timeout=30,
    )
    if not r.ok:
        print(f"Error {r.status_code} for {r.url}")
        print(r.text[:300])
        r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else []


def fetch_range(event_type, start, end):
    """Lambi range ko 30-din ke tukdon me todkar data laata hai."""
    s = datetime.strptime(start, "%Y-%m-%d")
    e = datetime.strptime(end, "%Y-%m-%d")
    all_data = []
    while s <= e:
        chunk_end = min(s + timedelta(days=CHUNK_DAYS - 1), e)
        all_data += fetch_events(
            event_type, s.strftime("%Y-%m-%d"), chunk_end.strftime("%Y-%m-%d")
        )
        s = chunk_end + timedelta(days=1)
    return all_data


def build_table(start, end):
    os.makedirs("data/raw", exist_ok=True)
    rows = []

    for etype in ["FLR", "CME", "GST"]:
        data = fetch_range(etype, start, end)

        with open(f"data/raw/{etype}_{start}_{end}.json", "w") as f:
            json.dump(data, f)

        for item in data:
            if etype == "FLR":
                rows.append({
                    "type": "Flare",
                    "id": item.get("flrID"),
                    "time": item.get("beginTime"),
                    "detail": item.get("classType"),
                    "link": item.get("link"),
                    "linked": len(item.get("linkedEvents") or []),
                })
            elif etype == "CME":
                rows.append({
                    "type": "CME",
                    "id": item.get("activityID"),
                    "time": item.get("startTime"),
                    "detail": item.get("sourceLocation"),
                    "link": item.get("link"),
                    "linked": len(item.get("linkedEvents") or []),
                })
            else:
                rows.append({
                    "type": "Geomagnetic Storm",
                    "id": item.get("gstID"),
                    "time": item.get("startTime"),
                    "detail": str(
                        [k.get("kpIndex") for k in (item.get("allKpIndex") or [])]
                    ),
                    "link": item.get("link"),
                    "linked": len(item.get("linkedEvents") or []),
                })

    df = pd.DataFrame(
        rows, columns=["type", "id", "time", "detail", "link", "linked"]
    )
    df["time"] = pd.to_datetime(df["time"], errors="coerce", utc=True)
    df = df.dropna(subset=["time"]).sort_values("time")
    df = df.drop_duplicates(subset=["type", "id"])
    return df


if __name__ == "__main__":
    df = build_table("2024-01-01", "2024-03-31")
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/events.csv", index=False)
    print(df.head())
    print(df["type"].value_counts())