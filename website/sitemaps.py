from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Project


class StaticSitemap(Sitemap):
    protocol = 'https'
    priority = 1.0

    def items(self):
        return ['website:home', 'website:projects']

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    protocol = 'https'
    priority = 0.7

    def items(self):
        return Project.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at
