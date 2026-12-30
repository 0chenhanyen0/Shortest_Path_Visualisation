from django.shortcuts import render

from django.http import JsonResponse

# Create your views here.


def home(request):
    return render(request, "home.html")


def dashboard(request):
    return render(request, "dashboard.html")


def page3(request):
    return render(request, "page3.html")


from django.http import JsonResponse
from django.shortcuts import render


def get_route(request):
    start_lat = float(request.GET.get("start_lat"))
    start_lng = float(request.GET.get("start_lng"))
    end_lat = float(request.GET.get("end_lat"))
    end_lng = float(request.GET.get("end_lng"))

    # 這裡替換成你自己的演算法（例如 NetworkX / Dijkstra / A*）
    # 目前先用直線中點當作測試假資料，驗證前後端串接
    mid_lat = (start_lat + end_lat) / 2
    mid_lng = (start_lng + end_lng) / 2

    path_coords = [
        [start_lat, start_lng],
        [mid_lat, mid_lng],
        [end_lat, end_lng],
    ]

    return JsonResponse({"path": path_coords})
