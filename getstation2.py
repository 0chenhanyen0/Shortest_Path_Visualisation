import json

# 假設你把這份 JSON 存成了 circle.json
with open("circle_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

line_id = data["lineId"]
edges = []  # 存放 (站A_ID, 站B_ID, 路線名稱)

for branch in data.get("stopPointSequences", []):
    stops = branch.get("stopPoint", [])
    # 過濾出 Zone 1 和 Zone 2 的站點
    valid_stops = [
        s for s in stops if "1" in str(s.get("zone")) or "2" in str(s.get("zone"))
    ]

    # 兩兩相鄰建立連線
    for i in range(len(valid_stops) - 1):
        u = valid_stops[i]
        v = valid_stops[i + 1]
        edges.append(
            {
                "from_id": u["id"],
                "from_name": u["name"].replace(" Underground Station", ""),
                "to_id": v["id"],
                "to_name": v["name"].replace(" Underground Station", ""),
                "line": line_id,
            }
        )

for e in edges[:5]:
    print(f"{e['from_name']} <---> {e['to_name']} ({e['line']})")
