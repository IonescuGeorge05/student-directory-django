from django.http import JsonResponse
from django.views.decorators.http import require_GET

STUDENTS = [
    {"id": 1, "name": "Ana Popescu", "year": 3},
    {"id": 2, "name": "Radu Ionescu", "year": 3},
]


# E2.c: lista studenților acceptă doar GET; orice altă metodă primește 405.
@require_GET
def student_list(request):
    return JsonResponse({"items": STUDENTS})


# E2.a: detaliile unui student după identificator.
@require_GET
def student_detail(request, student_id):
    for student in STUDENTS:
        if student["id"] == student_id:
            return JsonResponse(student)  # 200 implicit
    return JsonResponse({"detail": "Student inexistent"}, status=404)


# E2.b: verificarea stării serviciului.
@require_GET
def health(request):
    return JsonResponse({"status": "ok"})
