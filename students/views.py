from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

STUDENTS = [
    {"id": 1, "name": "Ana Popescu", "year": 3},
    {"id": 2, "name": "Radu Ionescu", "year": 3},
]


@csrf_exempt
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


def index(request):
    """Pagină de start care apelează automat toate endpoint-urile API."""
    html = """<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="utf-8">
<title>Student Directory — API demo</title>
<style>
body{font-family:system-ui,sans-serif;max-width:800px;margin:2rem auto;padding:0 1rem}
h2{margin-top:2rem}
pre{background:#f4f4f4;padding:1rem;border-radius:8px;overflow-x:auto}
code{color:#c7254e}
.ok{color:green}.bad{color:#b00}
</style>
</head>
<body>
<h1>Student Directory — demo API</h1>
<p>Endpoint-urile sunt apelate automat la încărcarea paginii.</p>
<div id="results"></div>
<script>
const endpoints = [
  ["GET /api/students/", "/api/students/", {method:"GET"}],
  ["GET /api/students/2/", "/api/students/2/", {method:"GET"}],
  ["GET /api/students/999/", "/api/students/999/", {method:"GET"}],
  ["GET /api/health/", "/api/health/", {method:"GET"}],
  ["POST /api/students/", "/api/students/", {method:"POST"}],
];
const out = document.getElementById("results");
for (const [label, url, opts] of endpoints) {
  fetch(url, opts).then(async r => {
    const body = await r.text();
    out.innerHTML += `<h2><code>${label}</code> &rarr;
      <span class="${r.ok ? "ok" : "bad"}">${r.status} ${r.statusText}</span></h2>
      <pre>${body || "(fara continut)"}</pre>`;
  });
}
</script>
</body>
</html>"""
    return HttpResponse(html)
