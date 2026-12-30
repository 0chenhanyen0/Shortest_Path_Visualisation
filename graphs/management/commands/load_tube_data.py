"""Django management command to load London Underground data"""

import requests
import math
from django.core.management.base import BaseCommand
from graphs.models import Station, Connection


class Command(BaseCommand):
    help = "Load London Underground stations and connections from TfL API"

    API_KEY = "7d6625640fb0419c85bd86796a032f44"
    LINES = [
        "circle",
        "district",
        #  "hammersmith-city",
        #  "jubilee",
        #  "metropolitan",
        #  "northern",
        #  "piccadilly",
        #  "victoria",
        #  "bakerloo",
        #  "central"
    ]

    def handle(self, *args, **options):
        self.stdout.write("Loading London Underground data...")

        stations_dict = {}
        connections = set()

        # Fetch data from each line
        for line in self.LINES:
            self.stdout.write(f"  Loading {line}...")
            try:
                url = f"https://api.tfl.gov.uk/Line/{line}/Route/Sequence/inbound"
                response = requests.get(
                    url, params={"app_key": self.API_KEY}, timeout=5
                )
                response.raise_for_status()
                data = response.json()

                # Process each branch
                for branch in data.get("stopPointSequences", []):
                    stops = branch.get("stopPoint", [])

                    for i, stop in enumerate(stops):
                        station_id = stop.get("id")
                        name = stop.get("name", "").replace(" Underground Station", "")
                        lat = stop.get("lat")
                        lon = stop.get("lon")
                        zone = stop.get("zone", "Unknown")

                        if not (lat and lon):
                            continue

                        # Store station
                        if station_id not in stations_dict:
                            stations_dict[station_id] = {
                                "name": name,
                                "lat": lat,
                                "lon": lon,
                                "zone": zone,
                            }

                        # Create connection to next station
                        if i > 0:
                            prev_id = stops[i - 1].get("id")
                            conn_key = tuple(sorted([prev_id, station_id]))
                            connections.add((conn_key[0], conn_key[1], line))

            except Exception as e:
                self.stdout.write(f"  Error loading {line}: {e}")

        # Find interchange stations

        # This is still needed to be fix for line
        line_count = {}
        for src, tgt, line in connections:
            line_count[src] = line_count.get(src, set()) | {line}
            line_count[tgt] = line_count.get(tgt, set()) | {line}

        # Save to database
        self.stdout.write(
            f"\nSaving {len(stations_dict)} stations and {len(connections)} connections..."
        )
        Station.objects.all().delete()
        Connection.objects.all().delete()

        db_stations = {}
        for sid, info in stations_dict.items():
            is_interchange = len(line_count.get(sid, set())) > 1
            station = Station.objects.create(
                station_id=sid,
                station_name=info["name"],
                latitude=info["lat"],
                longitude=info["lon"],
                zone=info["zone"],
                is_interchange=is_interchange,
            )
            print(
                f"Created station: {station.station_name}, zone: {station.zone}, coordinates({station.latitude}, {station.longitude})"
            )
            db_stations[sid] = station

        # Create connections
        for src_id, tgt_id, line in connections:
            if src_id in db_stations and tgt_id in db_stations:
                src = db_stations[src_id]
                tgt = db_stations[tgt_id]
                distance = math.sqrt(
                    (src.latitude - tgt.latitude) ** 2
                    + (src.longitude - tgt.longitude) ** 2
                )
                Connection.objects.create(
                    source=src, target=tgt, line=line, distance=distance
                )

        self.stdout.write(" Data loaded successfully!")
