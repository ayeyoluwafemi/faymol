from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from website.sitemaps import ProjectSitemap, StaticSitemap
from website.views import robots_txt

admin.site.site_header = 'femiayeyemi.com'
admin.site.site_title = 'femiayeyemi.com admin'
admin.site.index_title = 'Site content'

sitemaps = {'static': StaticSitemap, 'projects': ProjectSitemap}

urlpatterns = [
    path('manage/', admin.site.urls),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
         name='django.contrib.sitemaps.views.sitemap'),
    path('', include('website.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
