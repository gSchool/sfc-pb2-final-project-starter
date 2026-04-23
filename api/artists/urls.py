from django.urls import path
from . import views

urlpatterns = [
    path("favorites/", views.favorites_list, name="favorites_list"),
    path("artists/", views.artist_list, name="artist_list"),
    path("artists/detail/<str:artist_id>/", views.artist_detail, name="artist_detail"),
    path("favorites/add/<str:name>/", views.add_artist_to_favorites, name="add_artist_to_favorites"),
    path("artists/search/<str:name>/", views.artist_search, name="artist_search"),
    path("favorites/detail/<str:artist_id>/", views.favorite_detail, name="favorite_detail")
]