from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def test_post(request):
    if request.method == 'POST':
        return JsonResponse({"msg": "success"})
    if request.method == 'GET':
        return JsonResponse({"msg": "error"})

    return JsonResponse({"error": "Invalid request method"}, status=405)






def test_post2(request):
    if request.method == 'POST':
        return JsonResponse({"msg": "success"})
    if request.method == 'GET':
        return JsonResponse({"msg": "error"})
    return JsonResponse({"error": "Invalid request method"}, status=405)
