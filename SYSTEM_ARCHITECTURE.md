# System Architecture - London Underground Interactive Map

## 1. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER                               │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │               Web Browser                                │      │
│  │  ┌────────────────────────────────────────────────────┐  │      │
│  │  │  home.html / dashboard.html                        │  │      │
│  │  │  ├─ Leaflet.js v1.9.4 (Map Library)              │  │      │
│  │  │  ├─ OpenStreetMap Tiles (Background)             │  │      │
│  │  │  └─ Station Markers + Interactive UI             │  │      │
│  │  └────────────────────────────────────────────────────┘  │      │
│  │                      │                                    │      │
│  │                      ▼                                    │      │
│  │  ┌────────────────────────────────────────────────────┐  │      │
│  │  │  london_map.js                                     │  │      │
│  │  │  ├─ Fetch station data (GET /api/stations/)      │  │      │
│  │  │  ├─ Fetch connections (GET /api/connections/)    │  │      │
│  │  │  ├─ Handle map clicks (start/end points)         │  │      │
│  │  │  └─ Call route planning API                       │  │      │
│  │  └────────────────────────────────────────────────────┘  │      │
│  │                      │                                    │      │
│  │                      ▼                                    │      │
│  │  ┌────────────────────────────────────────────────────┐  │      │
│  │  │  custom.css                                        │  │      │
│  │  │  ├─ Navbar styling (#ac202d red)                  │  │      │
│  │  │  ├─ Map container (height: 500px, width: 100%)   │  │      │
│  │  │  └─ Button & UI components                        │  │      │
│  │  └────────────────────────────────────────────────────┘  │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                              │
                   HTTP Requests (AJAX)
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      BACKEND LAYER (Django)                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Django URL Router (tube/urls.py)                        │      │
│  │  ├─ /                 → home()                           │      │
│  │  ├─ /dashboard        → dashboard()                      │      │
│  │  ├─ /api/stations/    → returns station JSON data       │      │
│  │  ├─ /api/connections/ → returns connection JSON data    │      │
│  │  └─ /api/route/       → get_route() [route planning]    │      │
│  └──────────────────────────────────────────────────────────┘      │
│                              │                                     │
│                              ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Views (graphs/views.py)                                │      │
│  │  ├─ home(request)              → render home.html       │      │
│  │  ├─ dashboard(request)         → render dashboard.html  │      │
│  │  ├─ get_stations(request)      → JSON: all 272 stations │      │
│  │  ├─ get_connections(request)   → JSON: all 375 edges    │      │
│  │  └─ get_route(request)         → calls Dijkstra         │      │
│  │        input: start_lat, start_lng, end_lat, end_lng    │      │
│  │        output: path coordinates [lat, lng, lat, lng...] │      │
│  └──────────────────────────────────────────────────────────┘      │
│                              │                                     │
│                              ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Models (graphs/models.py)                              │      │
│  │  ├─ Station                                             │      │
│  │  │  ├─ station_id (TfL ID)                             │      │
│  │  │  ├─ station_name (e.g., "King's Cross")            │      │
│  │  │  ├─ latitude, longitude (WGS84)                     │      │
│  │  │  ├─ zone (1-9)                                      │      │
│  │  │  └─ is_interchange (boolean)                        │      │
│  │  │                                                     │      │
│  │  └─ Connection (ForeignKey links)                      │      │
│  │     ├─ source (Station)                                │      │
│  │     ├─ target (Station)                                │      │
│  │     ├─ line (e.g., "circle", "district")             │      │
│  │     └─ distance (Euclidean km)                         │      │
│  └──────────────────────────────────────────────────────────┘      │
│                              │                                     │
└─────────────────────────────────────────────────────────────────────┘
                              │
                   ORM Queries (SQL)
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    DATABASE LAYER                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  SQLite 3.45.3 (db.sqlite3 - 172 KB)                   │      │
│  │                                                         │      │
│  │  Tables:                                               │      │
│  │  ├─ graphs_station (272 rows)                         │      │
│  │  │  ├─ id, station_id, station_name, latitude,       │      │
│  │  │  │  longitude, zone, is_interchange               │      │
│  │  │  └─ Indexed by: station_id, is_interchange        │      │
│  │  │                                                     │      │
│  │  ├─ graphs_connection (375 rows)                      │      │
│  │  │  ├─ id, source_id, target_id, line, distance     │      │
│  │  │  └─ Foreign Keys: source → Station, target →      │      │
│  │  │     Station                                        │      │
│  │  │                                                     │      │
│  │  └─ Django Built-in Tables                           │      │
│  │     ├─ auth_user, auth_permission, auth_group       │      │
│  │     └─ django_sessions, django_migrations           │      │
│  │                                                       │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Data Flow Diagram

```
User Interaction Flow:
═══════════════════════

1. LOAD INITIAL MAP
   ┌─ User opens home.html
   └─ Browser executes london_map.js
      └─ AJAX: GET /api/stations/
         └─ Django: Station.objects.all() → JSON
            └─ Leaflet: Plot 272 markers on map
               └─ Add click handlers to each marker

2. USER SELECTS START & END POINTS
   ┌─ User clicks on "King's Cross" marker (start)
   ├─ User clicks on "Baker Street" marker (end)
   └─ Buttons show coordinates [51.53, -0.12] → [51.52, -0.16]

3. CALCULATE ROUTE (Dijkstra Algorithm)
   ┌─ User clicks "Find Route" button
   └─ AJAX: GET /api/route/?start_lat=51.53&start_lng=-0.12&end_lat=51.52&end_lng=-0.16
      └─ Django view: get_route()
         ├─ Fetch start & end Station objects from DB
         ├─ Call Dijkstra algorithm:
         │  ├─ Initialize: dist[start] = 0, pq = [(0, start)]
         │  ├─ Loop: pop min_dist node from heap
         │  │   ├─ Query DB: get neighbors via Connection
         │  │   ├─ Update distances to neighbors
         │  │   └─ Add to priority queue
         │  └─ When target visited: reconstruct path
         ├─ Build path coordinates: [(lat1, lng1), (lat2, lng2), ...]
         └─ Return JSON: {"path": [[51.53, -0.12], [51.527, -0.123], ...]}

4. DISPLAY RESULTS
   ┌─ Browser receives path JSON
   └─ Leaflet: Draw red polyline on map
      └─ Show: "Route found: 5 stops, 2.3 km"
```

---

## 3. Dijkstra Algorithm Integration

```
Request: GET /api/route/?start_lat=X&start_lng=Y&end_lat=X2&end_lng=Y2
   │
   ▼
graphs/views.py::get_route()
   │
   ├─ Parse query parameters
   ├─ Resolve coordinates to nearest Station objects
   │  └─ Query: Station.objects.filter(latitude≈X, longitude≈Y)
   │
   ├─ Call: shortest_path_project.py::run_dijkstra(G, source_node, target_node)
   │
   │  ├─ Initialize Dijkstra state:
   │  │  ├─ dist = {source: 0}
   │  │  ├─ parent = {source: None}
   │  │  ├─ visited = {}
   │  │  └─ pq = [(0, source)]  ← Binary heap
   │  │
   │  └─ Main loop until target visited:
   │     ├─ (current_dist, u) = heappop(pq)
   │     ├─ if u in visited: continue
   │     ├─ visited.add(u)
   │     │
   │     ├─ for each neighbor v of u:
   │     │  ├─ Query DB: edge_weight = Connection.objects.get(source=u, target=v).distance
   │     │  ├─ new_dist = current_dist + edge_weight
   │     │  ├─ if new_dist < dist[v]:
   │     │  │  ├─ dist[v] = new_dist
   │     │  │  ├─ parent[v] = u
   │     │  │  └─ heappush(pq, (new_dist, v))
   │     │  └─ [end for]
   │     └─ [end while]
   │
   ├─ Reconstruct path:
   │  └─ curr = target
   │     while curr != None:
   │        path.append(curr)
   │        curr = parent[curr]
   │     path.reverse()
   │
   └─ Return: {"path": path, "total_cost": dist[target], "visited_nodes": len(visited)}
      │
      └─ JSON → Browser → Leaflet → Draw on map
```

---

## 4. Data Loading Pipeline

```
Data Import Process:
════════════════════

Manual trigger:
   python3 manage.py load_tube_data
            │
            ▼
graphs/management/commands/load_tube_data.py::handle()
            │
            ├─ For each line in LINES = ["circle", "district", ...]:
            │  ├─ Fetch: https://api.tfl.gov.uk/Line/{line}/Route/Sequence/inbound
            │  │
            │  ├─ Parse JSON response:
            │  │  └─ data["stopPointSequences"]  ← List of branches
            │  │     └─ branch["stopPoint"]      ← List of stations in order
            │  │
            │  ├─ For each station in stops:
            │  │  ├─ Extract: station_id, name, lat, lon, zone
            │  │  └─ Store in stations_dict[station_id]
            │  │
            │  └─ For consecutive stations i, i+1:
            │     ├─ Create connection tuple (prev_id, curr_id, line)
            │     └─ Add to connections set (avoid duplicates)
            │
            ├─ Find interchange stations:
            │  └─ Count which lines each station serves
            │     └─ If count > 1 → is_interchange = True
            │
            ├─ Clear existing data:
            │  ├─ Station.objects.all().delete()
            │  └─ Connection.objects.all().delete()
            │
            ├─ Batch insert stations:
            │  └─ For each sid, info in stations_dict.items():
            │     └─ Station.objects.create(station_id, name, lat, lon, zone, is_interchange)
            │
            └─ Batch insert connections:
               └─ For each (src_id, tgt_id, line) in connections:
                  └─ Connection.objects.create(source, target, line, distance)
                     where distance = sqrt((lat1-lat2)² + (lon1-lon2)²)
                     
Result: Database populated with 272 stations + 375 connections ✓
```

---

## 5. File Structure

```
Tube/
├── tube/                           ← Django project config
│   ├── settings.py                 ← INSTALLED_APPS, DATABASE, STATIC_URL
│   ├── urls.py                     ← URL routing
│   └── wsgi.py
│
├── graphs/                         ← Django app
│   ├── models.py                   ← Station, Connection models
│   ├── views.py                    ← home(), dashboard(), get_route(), ...
│   ├── migrations/                 ← Database schema versions
│   │   └── 0002_rename_weight_...  ← Field rename migration
│   │
│   ├── templates/                  ← HTML templates
│   │   ├── base.html               ← Base template (extends bootstrap)
│   │   ├── home.html               ← Main map page (Leaflet.js)
│   │   ├── dashboard.html
│   │   └── navbar.html
│   │
│   ├── static/                     ← Static assets (CSS, JS)
│   │   ├── css/
│   │   │   └── custom.css          ← Navbar, map styling
│   │   └── js/
│   │       └── london_map.js       ← Map initialization, station/connection loading
│   │
│   └── management/commands/
│       └── load_tube_data.py       ← Data import command
│
├── db.sqlite3                       ← SQLite database (272 stations, 375 connections)
├── manage.py                        ← Django CLI
│
├── shortest_path_project.py         ← Dijkstra algorithm implementation
├── app.py                           ← Streamlit demo app (unused in Django)
│
└── ALGORITHM_CHART.md               ← Algorithm documentation
```

---

## 6. Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Frontend** | Leaflet.js | 1.9.4 | Interactive map display |
| **Frontend** | HTML5 / CSS3 | — | Page structure & styling |
| **Frontend** | JavaScript (Vanilla) | ES6 | Map interaction & AJAX |
| **Backend** | Django | 5.2.7 | Web framework |
| **Backend** | Python | 3.12.4 | Backend language |
| **Algorithm** | Dijkstra | Custom | Shortest path calculation |
| **Database** | SQLite | 3.45.3 | Data persistence |
| **API (External)** | TfL API | — | Station data source |
| **Maps (External)** | OpenStreetMap | — | Map tiles |

---

## 7. Request/Response Flow Example

```
USER FLOW: "Find route from King's Cross to Baker Street"
════════════════════════════════════════════════════════

1. FRONTEND (Browser)
   User clicks: King's Cross marker
   └─ Stores: start_coords = [51.5308, -0.1197]

2. USER clicks: Baker Street marker
   └─ Stores: end_coords = [51.5173, -0.1570]

3. USER clicks: "Find Route" button
   └─ AJAX POST: /api/route/
      Payload: {start_lat: 51.5308, start_lng: -0.1197,
                end_lat: 51.5173, end_lng: -0.1570}

4. BACKEND (Django)
   ├─ View: get_route(request)
   ├─ Parse parameters ✓
   ├─ Query DB:
   │  ├─ start_station = Station.objects.get(station_id=START_ID)
   │  └─ end_station = Station.objects.get(station_id=END_ID)
   │
   ├─ Call: run_dijkstra(G, start_station, end_station)
   │  └─ Dijkstra algorithm runs:
   │     ├─ Initialize distance[start] = 0
   │     ├─ Process nodes in order of distance
   │     ├─ Update distances via edge weights
   │     ├─ Reconstruct path when target reached
   │     └─ Returns: [King's Cross → Farringdon → Moorgate → Baker Street]
   │
   └─ Return JSON:
      {
        "path": [
          [51.5308, -0.1197],  ← King's Cross
          [51.5218, -0.1050],  ← Farringdon
          [51.5176, -0.0969],  ← Moorgate
          [51.5173, -0.1570]   ← Baker Street
        ],
        "total_distance": 2.3,
        "num_stops": 4,
        "num_transfers": 0
      }

5. FRONTEND (Browser)
   ├─ Receive JSON response
   ├─ Leaflet: Draw red polyline connecting path points
   ├─ Show: "Route found: 4 stops, 2.3 km"
   └─ User clicks on polyline → highlight connections ✓
```

---

**Generated**: December 2024  
**Project**: London Underground Interactive Map  
**Architecture Type**: MVC (Model-View-Controller) via Django  
**Deployment**: Development (can scale to production with PostgreSQL + Gunicorn + Nginx)
