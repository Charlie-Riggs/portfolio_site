import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio.models import Education, Experience, Profile, Project, ProjectImage, Skill

DATA_FILE = Path(__file__).resolve().parents[2] / "seed_data.json"


class Command(BaseCommand):
    help = "Load approved portfolio content. Existing records and admin edits are preserved."

    @transaction.atomic
    def handle(self, *args, **options):
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        Profile.objects.get_or_create(slug="charlie-riggs", defaults=data["profile"])
        education = data["education"]
        Education.objects.get_or_create(slug=education.pop("slug"), defaults=education)
        for entry in data["experience"]:
            Experience.objects.get_or_create(slug=entry.pop("slug"), defaults=entry)

        projects = {}
        for entry in data["projects"]:
            images = entry.pop("images")
            slug = entry.pop("slug")
            project, _ = Project.objects.get_or_create(slug=slug, defaults=entry)
            projects[slug] = project
            for entry_image in images:
                ProjectImage.objects.get_or_create(
                    project=project, asset=entry_image.pop("asset"), defaults=entry_image
                )
        for entry in data["skills"]:
            related = entry.pop("projects")
            skill, created = Skill.objects.get_or_create(name=entry.pop("name"), defaults=entry)
            if created:
                skill.projects.set(projects[slug] for slug in related)
        self.stdout.write(self.style.SUCCESS("Portfolio content seeded."))
