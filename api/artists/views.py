
import requests.exceptions
from django.http import JsonResponse
from .models import Artist, Favorite
from .artists_service import fetch_artist
import json

from django.views.decorators.csrf import csrf_exempt


def artist_list(request):
    """Gets all artists in Artist (seeded data, 4 artists)"""
    artists = list(Artist.objects.values("id", "artist_id", "name", "country", "hometown", "gender", "birthday", "tags"))
    return JsonResponse(artists, safe=False)


def artist_detail(request, artist_id):
    """Gets artist details for one artist given its artist_id"""
    try:
        artist = Artist.objects.get(artist_id=artist_id)
    except Artist.DoesNotExist:
        return JsonResponse({"error": "Artist not found"}, status=404)
    return JsonResponse({"artist": artist.to_dict()})


def artist_search(request, name):
    """Proxy to call MusicBrainz API to fetch an artist given their name, returns Artist"""
    if request.method == "GET":
        try: 
            artist = fetch_artist(name)
            return JsonResponse({"result": artist})
        except requests.exceptions.Timeout:
            return JsonResponse({"error": "MusicBrainz API timed out. Try again shortly."}, status=503)
        except requests.exceptions.ConnectionError:
            return JsonResponse({"error": "Could not connect to the MusicBrainz API."}, status=503)
        except requests.exceptions.HTTPError as e:
            return JsonResponse({"error": f"MusicBrainz API error: {e}"}, status=503)
        

@csrf_exempt
def add_artist_to_favorites(request, name):
    """Adds an Artist to Favorites and Artist given their name in the route"""
    if request.method == "POST":
        try: 
            artist = fetch_artist(name)
        except requests.exceptions.Timeout:
            return JsonResponse({"error": "MusicBrainz API timed out. Try again shortly."}, status=503)
        except requests.exceptions.ConnectionError:
            return JsonResponse({"error": "Could not connect to the MusicBrainz API."}, status=503)
        except requests.exceptions.HTTPError as e:
            return JsonResponse({"error": f"MusicBrainz API error: {e}"}, status=503)
        
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        
        rating = body.get("rating")
        comments = body.get("comments")
        times_seen_live = body.get("times_seen_live")

        if rating is None or times_seen_live is None:
            return JsonResponse({"error": "Rating and times_seen_live are required"}, status=400)
        
        
        favorite_added, created = Favorite.objects.get_or_create(
            artist_id=artist["artist_id"],
            defaults={
                "name": artist["name"],
                "rating": rating,
                "comments": comments,
                "times_seen_live": times_seen_live,
            },
        )

        artist_added, artist_created = Artist.objects.get_or_create(
            artist_id=artist["artist_id"],
            defaults={
                "name": artist["name"],
                "country": artist["country"],
                "hometown": artist["hometown"],
                "gender": artist["gender"],
                "birthday": artist["birthday"],
                "tags": artist["tags"]
            },
        )

        if created:
            return JsonResponse({"success": f"{artist['name']} added to  favorites!"}, status=201)
        else:
            return JsonResponse({"no_action": f"{artist['name']} is already added to favorites."})
    
    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def favorites_list(request):
    """GET /api/favorites/ — list all favorites"""
    if request.method == "GET":
        favorites = list(Favorite.objects.values("id", "artist_id", "name", "rating", "comments", "times_seen_live"))

        return JsonResponse(favorites, safe=False)
    
    return JsonResponse({"error": "Method not allowed"}, status=405)
    

@csrf_exempt
def favorite_detail(request, artist_id):    
    """GETs details on a Favorite"""
    try:
        favorite = Favorite.objects.get(pk=artist_id)
    except Favorite.DoesNotExist:
        return JsonResponse({"error": "Not found"}, status=404)
    
    if request.method == "GET":
        return JsonResponse({
            "id": favorite.id,
            "artist_id": favorite.artist_id,
            "name": favorite.name,
            "rating": favorite.rating,
            "comments": favorite.comments,
            "times_seen_live": favorite.times_seen_live,
        })
    
    """UPDATEs details on a Favorite"""
    if request.method == "PATCH":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        
        if "artist_id" in body:
            artist_id = body["artist_id"]
            if not Favorite.objects.filter(usgs_id=artist_id).exists():
                return JsonResponse({"error": f"Favorite with artist ID {artist_id} does not exist"}, status=404)
        if "rating" in body:
            favorite.rating = body["rating"]
        if "comments" in body:
            favorite.comments = body["comments"]
        if "times_seen_live" in body:
            favorite.times_seen_live = body["times_seen_live"]
        
        favorite.save()
        return JsonResponse({
            "id": favorite.id,
            "artist_id": favorite.artist_id,
            "name": favorite.name,
            "rating": favorite.rating,
            "comments": favorite.comments,
            "times_seen_live": favorite.times_seen_live,
        })
    
    if request.method == "DELETE":
        favorite.delete()
        return JsonResponse({}, status=204)
    