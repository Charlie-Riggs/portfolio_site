import json
from time import time

from django.contrib import messages
from django.db import DatabaseError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from .assistant import answer_question
from .forms import ContactForm
from .models import Education, Experience, Profile, Project, Skill


def profile():
    return Profile.objects.filter(slug="charlie-riggs").first()


def background():
    return {
        "profile": profile(),
        "education": Education.objects.all(),
        "work": Experience.objects.filter(leadership=False),
        "leadership": Experience.objects.filter(leadership=True),
        "skills": Skill.objects.all(),
    }


def home(request):
    return render(request, "portfolio/home.html", {
        "profile": profile(),
        "projects": Project.objects.prefetch_related("images"),
        "education": Education.objects.first(),
    })


def about(request):
    return render(request, "portfolio/about.html", background())


def projects(request):
    items = list(Project.objects.prefetch_related("images"))
    category = request.GET.get("category", "")
    technology = request.GET.get("technology", "")
    return render(request, "portfolio/projects.html", {
        "projects": [project for project in items
                     if (not category or project.category == category)
                     and (not technology or technology in project.tools)],
        "categories": sorted({item.category for item in items}),
        "technologies": sorted({tool for item in items for tool in item.tools}),
        "category": category,
        "technology": technology,
    })


def project_detail(request, slug):
    project = get_object_or_404(Project.objects.prefetch_related("images"), slug=slug)
    return render(request, "portfolio/detail.html", {"project": project})


def skills(request):
    return render(request, "portfolio/skills.html", {
        "skills": Skill.objects.prefetch_related("projects"),
    })


def resume(request):
    return render(request, "portfolio/resume.html", background())


def contact(request):
    form = ContactForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        if form.cleaned_data["website"]:
            return redirect("contact")
        last = request.session.get("last_contact_submission", 0)
        if time() - last < 45:
            form.add_error(None, "Please wait a moment before sending another message.")
        else:
            form.save()
            request.session["last_contact_submission"] = time()
            messages.success(request, "Thanks for reaching out. Your message was received.")
            return redirect("contact")
    return render(request, "portfolio/contact.html", {"form": form, "profile": profile()})


def assistant_info(request):
    return render(request, "portfolio/assistant.html")


@require_GET
def health(request):
    try:
        ready = Project.objects.exists()
    except DatabaseError:
        ready = False
    return HttpResponse(
        "ok\n" if ready else "unavailable\n",
        status=200 if ready else 503,
        content_type="text/plain",
        headers={"Cache-Control": "no-store"},
    )


@require_POST
def chat(request):
    try:
        data = json.loads(request.body)
        question = data.get("question", "").strip()
    except (AttributeError, ValueError, UnicodeError):
        return JsonResponse({"error": "Enter a valid question."}, status=400)
    if not 2 <= len(question) <= 500:
        return JsonResponse({"error": "Enter a question between 2 and 500 characters."}, status=400)
    now = time()
    recent = [stamp for stamp in request.session.get("chat_requests", []) if now - stamp < 60]
    if len(recent) >= 8:
        return JsonResponse({"error": "Please wait a moment before asking another question."}, status=429)
    request.session["chat_requests"] = recent + [now]
    answer, sources = answer_question(question, request.session.get("chat_project"))
    if sources:
        source = sources[0]["url"]
        project_index = reverse("projects")
        if source.startswith(project_index) and source != project_index:
            request.session["chat_project"] = source
        else:
            request.session.pop("chat_project", None)
    return JsonResponse({"answer": answer, "sources": sources})
