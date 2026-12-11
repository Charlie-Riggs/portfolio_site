from django.db import models
from django.urls import reverse


class Project(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    summary = models.TextField()
    business_problem = models.TextField()
    description = models.TextField()
    category = models.CharField(max_length=80)
    tools_used = models.TextField(help_text="One tool per line.")
    features = models.TextField()
    contributions = models.TextField()
    challenges = models.TextField()
    lessons_learned = models.TextField()
    business_value = models.TextField()
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    video_asset = models.CharField(max_length=200, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    featured = models.BooleanField(default=False)

    class Meta:
        ordering = ("display_order", "title")

    @property
    def tools(self):
        return self.tools_used.splitlines()

    def get_absolute_url(self):
        return reverse("project", args=[self.slug])

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, related_name="images", on_delete=models.CASCADE)
    asset = models.CharField(max_length=200, help_text="Path to a public static asset.")
    alt_text = models.CharField(max_length=240)
    caption = models.CharField(max_length=300, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "pk")
        constraints = [
            models.UniqueConstraint(fields=("project", "asset"), name="unique_project_asset")
        ]

    def __str__(self):
        return self.alt_text


class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=80)
    projects = models.ManyToManyField(Project, blank=True)

    class Meta:
        ordering = ("category", "name")

    def __str__(self):
        return self.name


class Experience(models.Model):
    slug = models.SlugField(unique=True)
    organization = models.CharField(max_length=150)
    role = models.CharField(max_length=150)
    period = models.CharField(max_length=80)
    location = models.CharField(max_length=80, blank=True)
    description = models.TextField()
    leadership = models.BooleanField(default=False)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "pk")

    def __str__(self):
        return f"{self.role}, {self.organization}"


class Education(models.Model):
    slug = models.SlugField(unique=True)
    institution = models.CharField(max_length=150)
    degree = models.CharField(max_length=150)
    majors = models.CharField(max_length=150)
    graduation = models.CharField(max_length=100)
    gpa = models.CharField(max_length=30)
    honors = models.TextField()

    def __str__(self):
        return self.institution


class Profile(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=100)
    headline = models.CharField(max_length=160)
    introduction = models.TextField()
    interests = models.TextField()
    headshot = models.CharField(max_length=200, blank=True)
    resume_asset = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=3000)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ("-submitted_at",)

    def __str__(self):
        return self.subject
