from django.conf import settings

from .models import Project


def site(request):
    return {
        'SITE_URL': settings.SITE_URL,
        'TURNSTILE_SITE_KEY': settings.TURNSTILE_SITE_KEY,
        'CONTACT_EMAIL': settings.CONTACT_RECIPIENT,
        'HAS_PROJECTS': Project.objects.filter(is_published=True).exists(),
    }
