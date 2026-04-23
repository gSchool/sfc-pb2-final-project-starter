"""Service for fetching from MusicBrainz API"""

import requests
import time as time_module

MUSICBRAINZ_BASE_URL = "https://musicbrainz.org/ws/2/artist/"



def fetch_artist(name):
    """Fetch artist from MusicBrainz API given a name"""

    query_string = f"artist:{name}"
    params = {"limit": 1, "fmt": "json", "query": query_string}

    last_exception = None
    for attempt in range(2):
        try:
            response = requests.get(MUSICBRAINZ_BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return _transform_artist_data(data)
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_exception = e
            if attempt < 2:
                time_module.sleep(1)
    
    raise last_exception
        

def _transform_artist_data(data):
    artists = data.get("artists", [])
    artist = artists[0]
    id = artist.get("id", "")
    name = artist.get("name", "")
    gender = artist.get("gender", "NA")
    country = artist.get("country", "")
    begin_area = artist.get("begin-area", {})
    hometown = begin_area.get("name", "")
    life_span = artist.get("life-span", {})
    birthday = life_span.get("begin", "")

    raw_tags = artist.get("tags", [])
    top_five = sorted(raw_tags, key=lambda x: x['count'], reverse=True)[:5]
    tags = [t["name"] for t in top_five]

    return {
        "artist_id": id,
        "name": name,
        "country": country,
        "hometown": hometown,
        "gender": gender or "NA",
        "birthday": birthday,
        "tags": tags or []
    }

