# ☀️ Solar Storm Observatory

An interactive Streamlit dashboard that explores solar flares, coronal
mass ejections (CMEs) and geomagnetic storms from NASA's DONKI database.

> Educational explorer. Not an operational space-weather warning system.

## Research question
What patterns appear across solar flares, CMEs and geomagnetic storms
in NASA's space-weather event records?

## Data sources
- NASA CCMC DONKI (Database Of Notifications, Knowledge, Information)
  https://ccmc.gsfc.nasa.gov/tools/DONKI/
- Endpoints used: FLR (flares), CME, GST (geomagnetic storms)
- Default period: 2024-01-01 to 2024-03-31
- Accessed: December 2026

## Methods
1. Fetched events in 30-day chunks from the DONKI API.
2. Saved raw JSON responses in `data/raw/`.
3. Built a tidy table (type, id, time, detail, link, linked-event count).
4. Removed duplicate events and records with invalid timestamps.
5. Visualized the timeline, weekly counts and flare classes with Plotly.

## Results (Jan-Mar 2024)
## Screenshots

![Weekly events](screenshots/weekly.png)

![Event details](screenshots/details.png)

## Results (Jan-Mar 2024)

- 177 flares, 296 CMEs, 3 geomagnetic storms in the selected period.
- Event counts peaked in the weeks around Jan 28 and Mar 24, 2024.
- Only 3 geomagnetic storms appear in this window, so conclusions about links between flares, CMEs and storms need a longer period.

## Limitations
- DONKI event links are analyst annotations, not proof of causation.
- Date proximity alone does not show that one event caused another.
- Only a short time window is analysed by default.
- DONKI data is research-quality, not an operational forecast.

## How to run
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
streamlit run app.py
```

## Acknowledgements
Data: NASA Community Coordinated Modeling Center (CCMC) DONKI.
This project is independent and not affiliated with NASA.
🔗 Live demo: https://solar-storm-observator-hckg4hjxupkb3bphxq6epj.streamlit.app/