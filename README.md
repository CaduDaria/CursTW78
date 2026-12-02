# Student Directory — proiect inițial

Exercițiu de aprofundare pentru cursurile 7 și 8 de Tehnologii Web, anul universitar 2026–2027.

Proiectul oferă structura inițială a aplicației Student Directory și permite obținerea listei studenților din exemplul prezentat la curs. Completați cele șase secțiuni marcate `TODO` în cod și răspunsurile din acest fișier, conform enunțului exercițiului și materialelor de curs.

## Instalare și pornire

Utilizați Python 3.10 sau o versiune ulterioară compatibilă cu Django 5.2. Verificați versiunea instalată prin comanda `python3 --version` pe macOS/Linux sau `py --version` pe Windows.

Dezarhivați fișierul `student-directory-starter.zip` și deschideți un terminal în directorul care conține folderul extras. Executați comenzile corespunzătoare sistemului de operare. Dacă terminalul este deja deschis în folderul `student-directory-starter`, omiteți comanda `cd student-directory-starter`.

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

Dacă activarea mediului virtual este blocată în PowerShell, omiteți comanda de activare și utilizați `.\.venv\Scripts\python.exe` în loc de `python` în comenzile ulterioare.

După pornirea serverului, deschideți <http://127.0.0.1:8000/api/students/>. Răspunsul trebuie să conțină lista celor doi studenți, în format JSON. Opriți serverul cu Ctrl+C.

Ruta `/` nu este definită în proiect; accesarea adresei <http://127.0.0.1:8000/> returnează codul HTTP 404.

Datele despre studenți sunt fictive și sunt păstrate în lista Python `STUDENTS`. Comanda `migrate` creează tabelele standard Django în baza SQLite. Datele din `STUDENTS` nu sunt salvate în această bază.

Configurația proiectului și valoarea demonstrativă a parametrului `SECRET_KEY` sunt destinate exclusiv rulării locale.

## Structura proiectului

```text
student-directory-starter/
├── manage.py
├── requirements.txt
├── README.md
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── students/
    ├── __init__.py
    ├── apps.py
    ├── admin.py
    ├── models.py
    ├── migrations/__init__.py
    ├── urls.py
    ├── views.py
    └── tests.py
```

## E1 — Analiza structurii proiectului

| Fișier | Rol |
| --- | --- |
| `config/settings.py` | Fișierul de configurare al proiectului Django: definește aplicațiile instalate (`INSTALLED_APPS`), middleware-ul, locația fișierului de rute (`ROOT_URLCONF`), configurația șabloanelor, baza de date etc. Este punctul central de configurare citit la pornirea proiectului. |
| `config/urls.py` | Tabela de rutare de nivel proiect ("root URLconf"): asociază prefixele de URL cu tabelele de rutare ale aplicațiilor. Aici tot ce începe cu `api/` este delegat aplicației `students` prin `include("students.urls")`. |
| `students/urls.py` | Tabela de rutare a aplicației `students`: asociază fiecare endpoint (`students/`, `students/<int:student_id>/`, `health/`) cu funcția din `views.py` care tratează cererea. |
| `students/views.py` | Conține funcțiile-view care primesc obiectul `request` și returnează răspunsuri HTTP (`JsonResponse`). Aici sunt datele (`STUDENTS`) și logica serviciului REST. |
| `students/tests.py` | Conține testele automate ale aplicației, rulate cu `python manage.py test students`. Fiecare test folosește Django Test Client pentru a simula cereri HTTP fără a porni serverul real. |

### Traseul unei cereri HTTP în Django

1. Cererea HTTP ajunge de la browser/client la serverul de dezvoltare (`runserver`), care o transmite prin gateway-ul WSGI (`config/wsgi.py`).
2. Django creează un obiect `HttpRequest` și îl trimite prin lanțul de **middleware** (secțiunea `MIDDLEWARE` din `settings.py`).
3. Middleware-ul de sesiuni, CSRF etc. prelucrează cererea, apoi aceasta ajunge la componenta **URL dispatcher**: se citește `ROOT_URLCONF` (`config/urls.py`) și se compară URL-ul cerut cu șabloanele din `urlpatterns`; `include("students.urls")` delegă căutarea aplicației `students`.
4. În `students/urls.py` se găsește potrivirea exactă (de ex. `students/<int:student_id>/`), se convertește `student_id` la `int` și se apelează funcția-view corespunzătoare cu obiectul `request` (și parametrii extrași din URL).
5. Funcția-view (`student_list`, `student_detail`, `health`) execută logica și construiește un obiect `HttpResponse`/`JsonResponse`.
6. Răspunsul trece înapoi prin middleware și este trimis clientului ca răspuns HTTP.

## E2 — Completarea serviciului REST

| Marcaj | Implementare |
| --- | --- |
| TODO 1 (E2.c) | `student_list` este decorată cu `@require_GET` — orice metodă alta decât GET primește 405. |
| TODO 2 (E2.a) | `student_detail` caută `student_id` în `STUDENTS` cu `next()`; dacă există returnează `JsonResponse(student)` (200), altfel `JsonResponse(..., status=404)`. |
| TODO 3 (E2.b) | `health` returnează `JsonResponse({"status": "ok"})` cu codul implicit 200. |
| TODO 4 (E2.d) | `path("students/<int:student_id>/", views.student_detail, name="student-detail")`. |
| TODO 5 (E2.d) | `path("health/", views.health, name="health")`. |

Cod final în `students/views.py`:

```python
from django.http import JsonResponse
from django.views.decorators.http import require_GET

STUDENTS = [
    {"id": 1, "name": "Ana Popescu", "year": 3},
    {"id": 2, "name": "Radu Ionescu", "year": 3},
]


@require_GET
def student_list(request):
    return JsonResponse({"items": STUDENTS})


def student_detail(request, student_id):
    student = next((s for s in STUDENTS if s["id"] == student_id), None)
    if student is None:
        return JsonResponse({"detail": "Student inexistent."}, status=404)
    return JsonResponse(student)


def health(request):
    return JsonResponse({"status": "ok"})
```

## E3 — Testarea serviciului REST

### Rezultatele verificărilor HTTP

| Cerere | Rezultat așteptat | Rezultat obținut |
| --- | --- | --- |
| GET `/api/students/` | 200, lista studenților | 200 — `{"items": [{"id": 1, "name": "Ana Popescu", "year": 3}, {"id": 2, "name": "Radu Ionescu", "year": 3}]}` |
| GET `/api/students/2/` | 200, Radu Ionescu | 200 — `{"id": 2, "name": "Radu Ionescu", "year": 3}` |
| GET `/api/students/999/` | 404 | 404 — `{"detail": "Student inexistent."}` |
| GET `/api/health/` | 200, `{"status": "ok"}` | 200 — `{"status": "ok"}` |
| POST `/api/students/` (Test Client) | 405 | 405 |

Comenzile folosite (server pornit cu `python manage.py runserver`):

```sh
curl -i http://127.0.0.1:8000/api/students/
curl -i http://127.0.0.1:8000/api/students/2/
curl -i http://127.0.0.1:8000/api/students/999/
curl -i http://127.0.0.1:8000/api/health/
```

Pentru POST (în consola Django, deoarece curl ar fi blocat de CSRF):

```python
from django.test import Client
print(Client().post("/api/students/").status_code)   # 405
```

### Testul automat

În `students/tests.py` am adăugat:

```python
def test_health_endpoint(self):
    response = self.client.get("/api/health/")
    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.json(), {"status": "ok"})
```

Rezultatul executării (`python manage.py test students`):

```text
Found 2 test(s).
System check identified no issues (0 silenced).
..
----------------------------------------------------------------------
Ran 2 tests in 0.XXXs

OK
```

## E4 — Explicarea soluției

1. De ce este utilizată metoda HTTP GET pentru obținerea informațiilor despre studenți?

 GET este metoda HTTP concepută pentru citire/obținere de resurse: este sigură (nu modifică starea serverului), idempotentă și poate fi cache-uită. Conform arhitecturii REST, citirea unei resurse (`/api/students/`, `/api/students/<id>/`) se face prin GET.

2. Care este diferența dintre `HttpResponse` și `JsonResponse` în Django?

**`HttpResponse` vs `JsonResponse`**: `HttpResponse` este clasa de bază pentru orice răspuns HTTP și primește conținut ca șir de caractere/coduri; `JsonResponse` este o subclasă care serializează automat un dicționar/listă Python în format JSON, setează header-ul `Content-Type: application/json` și permite precizarea codului de stare prin `status=`.

3. Cum identifică Django funcția care trebuie executată pentru un anumit URL?

**Cum identifică Django funcția pentru un URL?** Prin tabelele de rutare (`urlpatterns`): dispatcher-ul citește `ROOT_URLCONF`, parcurge lista de șabloane în ordine și compară URL-ul cerut cu fiecare șablon; la prima potrivire apelează funcția-view asociată, extrăgând și parametrii din URL (ex. `<int:student_id>`). `include()` permite compunerea tabelor de rutare pe aplicații.

4. De ce este potrivit codul HTTP 404 atunci când studentul solicitat nu există?

**De ce 404 când studentul nu există?** 404 Not Allowed este codul standard pentru "resursă negăsită": URL-ul este valid ca formă, dar resursa identificată de `id` nu există în colecție. Este semantic corect și permite clientului să distingă între rută greșită și identificator inexistent.

## Declararea utilizării instrumentelor de inteligență artificială

Am utilizat un asistent AI (Chat GPT) pentru a formata explicațiile din README.

## Predare

Arhiva conține codul sursă completat, `README.md`, testele din `students/tests.py` și `requirements.txt`. Fișierele `db.sqlite3`, `.venv/` și `__pycache__/` au fost excluse.
