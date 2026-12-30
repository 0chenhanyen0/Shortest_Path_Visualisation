    // 大倫敦大致邊界（西南角到東北角）
    const londonBounds = L.latLngBounds(
      [51.28, -0.51],
      [51.69, 0.33]
    );

 
    // 初始化地圖：中心在倫敦市中心，限制只能看倫敦範圍與縮放級別
    //setting center to King's Cross St. Pancras, limited to London Zone 2
    const map = L.map('map', {
      center: [51.53066, -0.123194],
      zoom: 12,
      minZoom: 10,
      maxZoom: 18,
      maxBounds: londonBounds,
      maxBoundsViscosity: 1.0 // 拖到邊界時會被拉回，不會拖出倫敦
    });

    // Loading OpenStreetMap 圖磚
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);