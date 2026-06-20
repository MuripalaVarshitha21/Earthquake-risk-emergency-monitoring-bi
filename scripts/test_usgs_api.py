import json
import sys
from datetime import datetime, timedelta, timezone

import requests


API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def test_usgs_api():
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=1)

    parameters = {
        "format": "geojson",
        "starttime": start_time.strftime("%Y-%m-%d"),
        "endtime": end_time.strftime("%Y-%m-%d"),
        "minmagnitude": 4.5,
        "orderby": "time",
        "limit": 5,
    }

    response = requests.get(
        API_URL,
        params=parameters,
        timeout=30,
    )

    print("Status code:", response.status_code)
    print("Request URL:", response.url)

    if response.status_code != 200:
        print(response.text)
        sys.exit(1)

    response_data = response.json()

    print(
        json.dumps(
            response_data,
            indent=2,
            ensure_ascii=False,
        )[:5000]
    )

    print(
        "\nEvents returned:",
        len(response_data.get("features", [])),
    )


if __name__ == "__main__":
    test_usgs_api()