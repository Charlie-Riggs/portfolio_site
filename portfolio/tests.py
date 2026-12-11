from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from .models import ContactMessage, Profile, Project, ProjectImage, Skill


@override_settings(OPENAI_API_KEY="", STORAGES={
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class PortfolioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_portfolio", stdout=StringIO())

    def test_seed_preserves_admin_edits(self):
        Profile.objects.update(email="public@example.com")
        call_command("seed_portfolio", stdout=StringIO())
        self.assertEqual(Project.objects.count(), 5)
        self.assertEqual(ProjectImage.objects.count(), 12)
        self.assertEqual(Skill.objects.values("name").distinct().count(), Skill.objects.count())
        self.assertEqual(Profile.objects.get().email, "public@example.com")

    def test_public_pages_and_filter(self):
        for name in ("home", "about", "projects", "skills", "resume", "contact", "assistant_info"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        for project in Project.objects.all():
            with self.subTest(project=project.slug):
                response = self.client.get(project.get_absolute_url())
                self.assertTemplateUsed(response, "portfolio/detail.html")
                for field in (
                    "title", "summary", "business_problem", "features", "contributions",
                    "challenges", "lessons_learned", "business_value",
                ):
                    self.assertContains(response, escape(getattr(project, field)))
                for tool in project.tools:
                    self.assertContains(response, tool)
                for image in project.images.all():
                    self.assertIsNotNone(finders.find(image.asset))
                    self.assertContains(response, image.asset)
                for target in (project.github_url, project.demo_url, project.video_asset):
                    if target:
                        self.assertContains(response, target)
        response = self.client.get(reverse("projects"), {"technology": "LangChain"})
        self.assertContains(response, "AI Job Search")
        self.assertNotContains(response, "Waco Regional Pickleball")
        self.assertContains(self.client.get(reverse("contact")), "https://www.linkedin.com/in/charlie-riggs-baylor-scholar")
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)

    def test_readiness_requires_seeded_projects(self):
        url = reverse("health")
        self.assertContains(self.client.get(url), "ok")
        Project.objects.all().delete()
        response = self.client.get(url)
        self.assertContains(response, "unavailable", status_code=503)
        self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_admin_login_and_model_permissions(self):
        users = get_user_model().objects
        users.create_user("visitor", password="local-test-password")
        staff = users.create_user("staff", password="local-test-password", is_staff=True)
        users.create_superuser("admin", password="local-test-password")
        project_url = reverse("admin:portfolio_project_changelist")
        messages_url = reverse("admin:portfolio_contactmessage_changelist")
        project = Project.objects.first()
        edit_url = reverse("admin:portfolio_project_change", args=[project.pk])
        message = ContactMessage.objects.create(
            name="QA", email="qa@example.com", subject="Private QA message", message="Fixture only."
        )
        message_url = reverse("admin:portfolio_contactmessage_change", args=[message.pk])
        self.assertEqual(self.client.get(message_url).status_code, 302)
        for username in ("visitor", "staff", "admin"):
            self.assertTrue(self.client.login(username=username, password="local-test-password"))
            expected = {"visitor": 302, "staff": 403, "admin": 200}[username]
            for url in (project_url, messages_url, message_url):
                self.assertEqual(self.client.get(url).status_code, expected)
            self.client.logout()
        staff.user_permissions.add(Permission.objects.get(codename="view_project"))
        self.assertTrue(self.client.login(username="staff", password="local-test-password"))
        self.assertEqual(self.client.get(project_url).status_code, 200)
        self.assertEqual(self.client.post(edit_url, {"title": "Unauthorized change"}).status_code, 403)
        self.assertEqual(self.client.get(messages_url).status_code, 403)
        self.assertNotContains(self.client.get(reverse("contact")), message.subject)

    def test_contact_csrf_validation_and_spam_checks(self):
        client = Client(enforce_csrf_checks=True)
        url = reverse("contact")
        form = {
            "name": "Test Visitor", "email": "visitor@example.com",
            "subject": "Portfolio QA", "message": "This is a test message.",
        }
        self.assertEqual(client.post(url, form).status_code, 403)
        client.get(url)
        form["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
        self.assertContains(client.post(url, form | {"email": "invalid"}), "Enter a valid email")
        self.assertEqual(client.post(url, form | {"website": "spam"}).status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertEqual(client.post(url, form).status_code, 302)
        self.assertContains(client.post(url, form), "Please wait")
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_assistant_grounded_answers(self):
        url = reverse("chat")
        def ask(question):
            return self.client.post(url, {"question": question}, content_type="application/json").json()
        digits = ask("What was the digit classifier accuracy?")
        self.assertIn("97.78%", digits["answer"])
        self.assertEqual(digits["sources"][0]["url"], "/projects/handwritten-digit-classification/")
        self.assertIn("confusion matrix", ask("What did he learn?")["answer"])
        self.assertIn("GitHub repository", ask("Where is the pickleball repo?")["answer"])
        self.assertIn("Finance", ask("What is Charlie studying at Baylor?")["answer"])
        self.assertEqual(ask("What is the weather today?")["sources"], [])
