from django.contrib import admin

from .models import ContactMessage, Education, Experience, Profile, Project, ProjectImage, Skill


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "display_order", "featured")
    list_filter = ("category", "featured")
    search_fields = ("title", "summary", "tools_used")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProjectImageInline]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "submitted_at", "reviewed")
    list_filter = ("reviewed", "submitted_at")
    search_fields = ("subject", "name", "email")
    readonly_fields = ("name", "email", "subject", "message", "submitted_at")

    def has_add_permission(self, request):
        return False


admin.site.register([ProjectImage, Skill, Experience, Education, Profile])
admin.site.site_header = "Charlie Riggs | Portfolio administration"
