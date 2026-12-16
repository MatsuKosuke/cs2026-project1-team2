"""Re-download data/query.csv from the USGS ComCat API (same query the teacher used).
The CSV is committed, so you normally do not need to run this."""
import urllib.request
from pathlib import Path

URL = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv"
       "&starttime=2000-01-01&endtime=2025-12-31"
       "&minlatitude=24&maxlatitude=46&minlongitude=122&maxlongitude=150"
       "&minmagnitude=4.5&orderby=time-asc")

if __name__ == "__main__":
    out = Path(__file__).parent / "query.csv"
    urllib.request.urlretrieve(URL, out)
    print("saved", out)
