# Student Directory — Servicii REST cu Django

Exercițiu de aprofundare pentru cursurile 7 și 8 de Tehnologii Web (2026–2027): un serviciu REST minimal, construit cu Django, care expune o colecție de studenți.

Endpoint-uri disponibile:

| Metodă | URL | Descriere |
| --- | --- | --- |
| GET | `/api/students/` | lista studenților |
| GET | `/api/students/<id>/` | un student după identificator (404 dacă nu există) |
| GET | `/api/health/` | verificarea stării serviciului: `{"status": "ok"}` |

Orice altă metodă HTTP (de exemplu POST) către aceste adrese returnează 405.

## Instalare și pornire

Cerințe: Python 3.10 sau mai nou și Django 5.2 (instalat din `requirements.txt`).

macOS / Linux:

```sh
cd student-directory-starter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py test students
python manage.py runserver
```

Windows PowerShell:

```powershell
cd student-directory-starter
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py test students
python manage.py runserver
```

După pornire, serverul răspunde la <http://127.0.0.1:8000/api/students/>. Datele sunt fictive și se află în lista Python `STUDENTS` din `students/views.py`; baza SQLite creată de `migrate` conține doar tabelele standard Django.

## Structura proiectului

```text
student-directory-starter/
├── manage.py
├── requirements.txt
├── README.md
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── students/
    ├── apps.py
    ├── admin.py
    ├── models.py
    ├── migrations/
    ├── urls.py
    ├── views.py
    └── tests.py
```

## E1 — Analiza structurii proiectului

| Fișier | Rol |
| --- | --- |
| `config/settings.py` | Configurația întregului proiect: aplicațiile instalate (`INSTALLED_APPS`), lanțul de middleware, modulul de rute principal (`ROOT_URLCONF`), baza de date (SQLite), limba și fusul orar, `DEBUG`, `ALLOWED_HOSTS` și `SECRET_KEY`. |
| `config/urls.py` | Tabela de rute principală (rădăcina). Conține ruta `admin/` și delegă tot ce începe cu `api/` către `students.urls` prin `include()`. |
| `students/urls.py` | Tabela de rute a aplicației `students`: asociază fiecare cale (`students/`, `students/<int:student_id>/`, `health/`) cu funcția corespunzătoare din `views.py`. Prefixul `api/` este deja consumat în `config/urls.py`. |
| `students/views.py` | Logica de tratare a cererilor. Fiecare view primește un `HttpRequest` și returnează un răspuns (aici `JsonResponse`). Aici se află și lista `STUDENTS` cu datele fictive. |
| `students/tests.py` | Testele automate ale aplicației. Clasa `StudentsApiTests` folosește clientul de test Django (`self.client`) pentru a trimite cereri fără server pornit și verifică codul HTTP și JSON-ul returnat. Se rulează cu `python manage.py test students`. |

### Traseul unei cereri HTTP

Exemplu: `GET /api/students/2/`.

1. Clientul (browser, `curl`) trimite cererea HTTP către serverul de dezvoltare pornit cu `runserver`.
2. Serverul o preia prin interfața WSGI (`config/wsgi.py`), iar Django construiește un obiect `HttpRequest` cu metoda, calea, antetele și corpul cererii.
3. Cererea trece prin lanțul de middleware din `settings.py`, în ordinea definită (securitate, sesiuni, `CommonMiddleware`, protecție CSRF, autentificare, mesaje, protecție clickjacking). Orice middleware poate modifica cererea sau poate opri procesarea și răspunde direct.
4. Django folosește `ROOT_URLCONF` (`config.urls`) pentru a găsi view-ul. Ruta `api/` se potrivește și restul căii (`students/2/`) este căutat în `students/urls.py`, unde se potrivește `students/<int:student_id>/`. Convertorul `int` transformă `2` în număr întreg și îl transmite view-ului ca argument `student_id`. Dacă nicio rută nu se potrivește, Django generează răspunsul 404.
5. Se execută funcția view `student_detail(request, student_id=2)`. Decoratorul `require_GET` verifică întâi metoda; pentru altă metodă, view-ul nu mai rulează și se returnează 405. View-ul caută studentul în `STUDENTS` și returnează `JsonResponse` cu datele lui (200) sau cu un mesaj de eroare și codul 404.
6. Răspunsul parcurge din nou middleware-ul, în ordine inversă, iar serverul WSGI îl trimite clientului: linia de stare, antetele (`Content-Type: application/json`) și corpul JSON.

## E2 — Completarea serviciului REST

- **E2.a** — `student_detail(request, student_id)` parcurge `STUDENTS` și returnează studentul găsit (200) sau `{"detail": "Student inexistent"}` cu status 404.
- **E2.b** — `health(request)` returnează `{"status": "ok"}` cu status 200.
- **E2.c** — `student_list` este decorată cu `@require_GET`, deci POST (sau PUT, DELETE etc.) primește 405. Am aplicat același decorator și pe celelalte două view-uri, pentru că toate endpoint-urile sunt doar de citire.
- **E2.d** — în `students/urls.py` am adăugat `students/<int:student_id>/` (convertor `int`, deci `/api/students/abc/` dă 404 din rutare) și `health/`.

## E3 — Testarea serviciului REST

Testul cerut pentru `/api/health/` este `test_health_returns_ok` în `students/tests.py` (verifică codul 200 și JSON-ul `{"status": "ok"}`). Am adăugat și teste pentru `/api/students/<id>/` (găsit și negăsit) și pentru POST pe `/api/students/` (405).

Versiuni utilizate: Python 3.13.18, Django 5.2.20.

### Rezultatul testelor automate

```text
$ python manage.py test students -v 2
Found 5 test(s).
System check identified no issues (0 silenced).
test_health_returns_ok (students.tests.StudentsApiTests.test_health_returns_ok) ... ok
test_list_rejects_post (students.tests.StudentsApiTests.test_list_rejects_post) ... ok
test_list_returns_json (students.tests.StudentsApiTests.test_list_returns_json) ... ok
test_student_detail_found (students.tests.StudentsApiTests.test_student_detail_found) ... ok
test_student_detail_not_found (students.tests.StudentsApiTests.test_student_detail_not_found) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.010s

OK
```

### Verificarea celor cinci cereri

Cererile GET, cu serverul pornit prin `python manage.py runserver`:

```text
$ curl -i http://127.0.0.1:8000/api/students/
HTTP/1.1 200 OK
Content-Type: application/json

{"items": [{"id": 1, "name": "Ana Popescu", "year": 3}, {"id": 2, "name": "Radu Ionescu", "year": 3}]}

$ curl -i http://127.0.0.1:8000/api/students/2/
HTTP/1.1 200 OK
Content-Type: application/json

{"id": 2, "name": "Radu Ionescu", "year": 3}

$ curl -i http://127.0.0.1:8000/api/students/999/
HTTP/1.1 404 Not Found
Content-Type: application/json

{"detail": "Student inexistent"}

$ curl -i http://127.0.0.1:8000/api/health/
HTTP/1.1 200 OK
Content-Type: application/json

{"status": "ok"}
```

Cererea POST, prin Django Test Client (care nu aplică verificarea CSRF):

```text
$ python manage.py shell
>>> from django.test import Client, override_settings
>>> with override_settings(ALLOWED_HOSTS=["testserver"]):
...     print(Client().post("/api/students/").status_code)
Method Not Allowed (POST): /api/students/
405
```

| Cerere | Rezultat obținut |
| --- | --- |
| GET `/api/students/` | 200, lista studenților |
| GET `/api/students/2/` | 200, Radu Ionescu |
| GET `/api/students/999/` | 404, student inexistent |
| GET `/api/health/` | 200, `{"status": "ok"}` |
| POST `/api/students/` | 405, metodă nepermisă |

## E4 — Explicarea soluției

1. **De ce GET pentru obținerea informațiilor despre studenți?**
   GET se folosește când vrei doar să citești date, fără să le schimbi pe server. Poți repeta cererea de câte ori vrei și primești același rezultat, iar linkul se poate deschide direct în browser. Pentru adăugat, modificat sau șters se folosesc POST, PUT și DELETE.

2. **Diferența dintre `HttpResponse` și `JsonResponse`.**
   `HttpResponse` e răspunsul general: îi dai text sau HTML și trimite implicit `text/html`. `JsonResponse` primește un dicționar sau o listă din Python, o transformă în JSON și pune singur `Content-Type: application/json`. La un API e mai comod cu `JsonResponse`, pentru că nu convertești tu datele.

3. **Cum găsește Django funcția pentru un URL?**
   Se uită în `ROOT_URLCONF` (`config/urls.py`) și compară calea cererii cu rutele din `urlpatterns`, în ordine. `include("students.urls")` trimite restul căii în fișierul de rute al aplicației. Prima rută care se potrivește decide funcția, iar părțile din URL ca `<int:student_id>` ajung ca argumente. Dacă nu se potrivește nimic, răspunsul e 404.

4. **De ce 404 când studentul nu există?**
   Pentru că resursa cerută, de exemplu `/api/students/999/`, nu există. Cererea e scrisă corect (deci nu e 400) și serverul merge (deci nu e 500), așa că 404 spune clar clientului ce s-a întâmplat. Un 200 pentru un student inexistent ar induce în eroare.

## Declararea utilizării instrumentelor de inteligență artificială

Am folosit Claude (Anthropic) ca asistent pentru acest exercițiu: pentru explicarea enunțului, pentru implementarea din `views.py`, `urls.py`, `tests.py` și pentru redactarea README-ului, inclusiv a răspunsurilor din E4. Am verificat rezultatul rulând `python manage.py check`, `python manage.py test students` și cererile `curl` din secțiunea E3, iar rezultatele de mai sus provin din aceste rulări. Am citit codul și explicațiile și le-am verificat față de materialele de curs.
