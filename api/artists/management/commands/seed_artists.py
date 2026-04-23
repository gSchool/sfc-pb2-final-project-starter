"""Seed database from data/artists.json"""

import json
from pathlib import Path
from django.core.management.base import BaseCommand
from artists.models import Artist


class Command(BaseCommand):
    help = "Seed the database with artists from artists.json"

    def handle(self, *args, **options):
        data_file = Path(__file__).resolve().parent.parent.parent.parent / "data" / "artists.json"

        if not data_file.exists():
            self.stderr.write(f"Data file not found: {data_file}")
            return

        with open(data_file, "r") as f:
            data = json.load(f)

        created = 0
        skipped = 0
        for raw in data.get("artists", []):
            if Artist.objects.filter(artist_id=raw["id"]).exists():
                skipped += 1
                continue

            Artist.objects.create(
                artist_id=raw["id"],
                name=raw["name"],
                country=raw["country"],
                hometown=raw["hometown"],
                gender=raw["gender"],
                birthday=raw["birthday"],
                tags=raw["tags"],
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(f"Seed complete: {created} created, {skipped} skipped.")
        )
