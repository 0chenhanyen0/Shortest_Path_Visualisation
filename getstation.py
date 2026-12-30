import requests

# 1. 設定參數
APP_KEY = "7d6625640fb0419c85bd86796a032f44"  # 若暫時沒填也能低頻率測試
LINE_ID = "circle"

url = f"https://api.tfl.gov.uk/Line/circle/Route/Sequence/inbound"

params = {"app_key": APP_KEY}

# 2. sending request to TFL API
response = requests.get(url, params=params)
response.raise_for_status()
data = response.json()
x = 0
# 3. 解析站點順序與 Zone
# 3. Parse station order and Zone information
# stopPointSequences 包含該路線的所有支線路徑

for branch_idx, branch in enumerate(data.get("stopPointSequences", [])):
    print(f"=== {LINE_ID.upper()} 路線 - 路徑分支 {branch_idx + 1} ===")

    for order, stop in enumerate(branch.get("stopPoint", []), start=1):
        station_name = stop.get("name").replace(" Underground Station", "")
        station_id = stop.get("id")
        latitude = stop.get("lat")
        longitude = stop.get("lon")
        zone = stop.get("zone", "未知")  # 取得所屬收費區 (例如 '1', '2', '1/2')

        # 過濾：只印出包含 Zone 1 或 Zone 2 的站點
        if "1" in str(zone) or "2" in str(zone):
            x += 1
            print(
                # f"第 {order:02d} 站, {station_name:<25}, Zone: {zone:<4},ID:"
                # f" {station_id}  Coordinate:({longitude}, {latitude})"
                f"     ({station_id}, {station_name:<25}, {zone:<4}, ({longitude}, {latitude}))"
            )
print(f"Total stations in Zone 1 or 2: {x}")
