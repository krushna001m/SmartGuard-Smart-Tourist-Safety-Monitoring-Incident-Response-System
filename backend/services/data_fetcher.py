import requests
import csv
from io import StringIO

# Example public dataset (replace with your chosen URL later)
CRIME_DATA_URL = "https://raw.githubusercontent.com/example/crime-data/main/pune_crime_zones.csv"


def fetch_crime_data():
    """
    Fetch raw crime data from an internet source.
    Returns a list of dicts:
    [
      {
        'name': str,
        'latitude': float,
        'longitude': float,
        'risk_level': str
      }
    ]
    """

    response = requests.get(CRIME_DATA_URL, timeout=10)
    response.raise_for_status()

    csv_data = csv.DictReader(StringIO(response.text))

    records = []

    for row in csv_data:
        records.append({
            "name": row["area_name"],
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
            "risk_level": row["crime_rate"].upper()
        })

    return records
