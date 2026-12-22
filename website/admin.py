from django.contrib import admin

from .models import Enquiry, Project, ProjectImage, Testimonial


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ('image', 'caption', 'order')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'status', 'is_featured', 'is_published', 'order')
    list_editable = ('is_featured', 'is_published', 'order')
    list_filter = ('is_published', 'is_featured', 'status', 'category')
    search_fields = ('title', 'tagline', 'summary', 'technologies')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProjectImageInline]
    fieldsets = (
        (None, {'fields': ('title', 'slug', 'tagline', 'category', 'summary', 'image')}),
        ('Story', {'fields': ('problem', 'solution', 'features', 'highlights')}),
        ('Details', {'fields': ('role', 'technologies')}),
        ('Links', {'fields': ('status', 'live_url', 'live_label', 'demo_note', 'repo_url')}),
        ('Publishing', {'fields': ('is_published', 'is_featured', 'order')}),
    )


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'organisation', 'is_published', 'order')
    list_editable = ('is_published', 'order')
    search_fields = ('name', 'organisation', 'quote')


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'organisation', 'project_type', 'created_at',
                    'email_sent', 'handled')
    list_editable = ('handled',)
    list_filter = ('handled', 'project_type', 'email_sent')
    search_fields = ('name', 'email', 'organisation', 'message')
    readonly_fields = ('name', 'email', 'organisation', 'project_type', 'message',
                       'created_at', 'email_sent')

    def has_add_permission(self, request):
        return False
