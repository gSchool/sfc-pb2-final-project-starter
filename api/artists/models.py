from django.db import models

# Create your models here.

class Artist(models.Model):
    '''An artist sourced from MusicBrainz'''
    artist_id = models.CharField(max_length=200, unique=True)
    name = models.CharField(max_length=300)
    country = models.CharField(max_length=5)
    hometown = models.CharField(max_length=300)
    gender = models.CharField(max_length=10, default="n/a")
    birthday = models.CharField(max_length=30)
    tags = models.JSONField(default=list, blank=True)


    def __str__(self):
        return f"{self.name} — {self.hometown}, {self.country}"
    
    def to_dict(self):
        return {
            "id": self.artist_id,
            "name": self.name,
            "country": self.country,
            "hometown": self.hometown,
            "gender": self.gender,
            "birthday": self.birthday,
            "tags": self.tags,
        }
    

class Favorite(models.Model):
    """A Favorite with info from Artist"""
    artist_id = models.CharField(max_length=200, unique=True)
    name = models.CharField(max_length=300)
    rating = models.FloatField(default=0.0)
    comments = models.TextField(null=True, blank=True)
    times_seen_live = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name}, Rating: {self.rating}, Times Seen Live: {self.times_seen_live}"
    
    def to_dict(self):
        return {
            "id": self.artist_id,
            "name": self.name,
            "rating": self.rating,
            "comments": self.comments,
            "times_seen_live": self.times_seen_live,
        }