from django.shortcuts import render
from .models import Station, Connection
import json
from django.core.serializers import serialize

# Create your views here.


def home(request):
    return render(request, "home.html")


def dashboard(request):
    # Fetch all stations and connections for the map
    stations = Station.objects.all()
    connections = Connection.objects.all()

    # Serialize stations to JSON
    stations_json = []
    for station in stations:
        stations_json.append(
            {
                "id": station.id,
                "name": station.station_name,
                "latitude": station.latitude,
                "longitude": station.longitude,
                "zone": station.zone,
                "is_interchange": station.is_interchange,
            }
        )

    # Serialize connections to JSON
    connections_json = []
    for connection in connections:
        connections_json.append(
            {
                "source_id": connection.source.id,
                "target_id": connection.target.id,
                "source_name": connection.source.station_name,
                "target_name": connection.target.station_name,
                "line": connection.line,
                "weight": connection.weight,
                "source_lat": connection.source.latitude,
                "source_lng": connection.source.longitude,
                "target_lat": connection.target.latitude,
                "target_lng": connection.target.longitude,
            }
        )

    context = {
        "stations_json": json.dumps(stations_json),
        "connections_json": json.dumps(connections_json),
        "total_stations": len(stations_json),
        "total_connections": len(connections_json),
    }

    return render(request, "dashboard.html", context)
