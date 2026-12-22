from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Enquiry, Project, Testimonial

VALID = {
    'name': 'Ada Baker',
    'email': 'ada@example.com',
    'organisation': 'Baker Foods',
    'project_type': 'business',
    'message': 'We track invoices in spreadsheets and want a proper system for our two shops.',
}


@override_settings(TURNSTILE_SECRET_KEY='', EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class ContactFormTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        call_command('createcachetable', verbosity=0)

    def setUp(self):
        cache.clear()

    def test_valid_enquiry_is_saved_and_emailed(self):
        response = self.client.post(reverse('website:home'), VALID)
        self.assertRedirects(response, reverse('website:home') + '#contact', fetch_redirect_response=False)
        enquiry = Enquiry.objects.get()
        self.assertTrue(enquiry.email_sent)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].reply_to, ['ada@example.com'])

    def test_honeypot_drops_silently(self):
        response = self.client.post(reverse('website:home'), {**VALID, 'website': 'http://spam'})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Enquiry.objects.exists())
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_form_shows_errors(self):
        response = self.client.post(reverse('website:home'), {**VALID, 'email': 'nope', 'message': 'hi'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address')
        self.assertContains(response, 'at least 20 characters')
        self.assertFalse(Enquiry.objects.exists())

    def test_rate_limit(self):
        for _ in range(3):
            self.client.post(reverse('website:home'), VALID)
        response = self.client.post(reverse('website:home'), VALID)
        self.assertContains(response, 'Too many messages')
        self.assertEqual(Enquiry.objects.count(), 3)

    @override_settings(TURNSTILE_SECRET_KEY='secret')
    def test_failed_turnstile_blocks(self):
        with mock.patch('website.views.verify_turnstile', return_value=False):
            response = self.client.post(reverse('website:home'), VALID)
        self.assertContains(response, 'security check did not complete')
        self.assertFalse(Enquiry.objects.exists())

    def test_email_failure_still_saves_enquiry(self):
        with mock.patch('django.core.mail.EmailMessage.send', side_effect=OSError('smtp down')):
            response = self.client.post(reverse('website:home'), VALID)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Enquiry.objects.get().email_sent)


def make_project(**kwargs):
    defaults = dict(title='Ledger app', slug='ledger-app', tagline='Money, tracked properly',
                    category='Fintech', summary='A ledger.', problem='The problem text',
                    solution='The solution text', features='Wallets\nReports', is_published=True)
    defaults.update(kwargs)
    return Project.objects.create(**defaults)


class PageTests(TestCase):
    def test_home_renders_without_content(self):
        response = self.client.get(reverse('website:home'))
        self.assertContains(response, 'I build software that solves real problems')
        self.assertContains(response, "Let's build your solution")
        self.assertNotContains(response, "Products I've built and run")

    def test_home_shows_featured_published_projects(self):
        make_project(live_url='https://demo.example.com/', status=Project.STATUS_DEMO)
        make_project(title='Hidden draft', slug='draft', is_published=False)
        make_project(title='Not featured', slug='nf', is_featured=False)
        Testimonial.objects.create(name='Jo', quote='Great work.')
        response = self.client.get(reverse('website:home'))
        self.assertContains(response, 'Ledger app')
        self.assertContains(response, 'Try the live demo')
        self.assertNotContains(response, 'Hidden draft')
        self.assertNotContains(response, '>Not featured<')
        self.assertContains(response, 'All 2 projects')
        self.assertContains(response, 'Great work.')

    def test_project_pages(self):
        make_project()
        make_project(title='Hidden', slug='hidden', is_published=False)
        detail = self.client.get('/projects/ledger-app/')
        self.assertContains(detail, 'The problem text')
        self.assertContains(detail, '<li>Reports</li>', html=True)
        self.assertEqual(self.client.get('/projects/hidden/').status_code, 404)
        listing = self.client.get('/projects/')
        self.assertContains(listing, 'Ledger app')
        self.assertNotContains(listing, 'Hidden')

    def test_projects_nav_link_only_when_published(self):
        self.assertNotContains(self.client.get('/'), 'href="/projects/"')
        make_project()
        self.assertContains(self.client.get('/'), 'href="/projects/"')

    def test_load_portfolio_command(self):
        call_command('load_portfolio', verbosity=0, stdout=open('/dev/null', 'w'))
        self.assertEqual(Project.objects.filter(is_published=True).count(), 3)
        finance = Project.objects.get(slug='eden-finance')
        self.assertEqual(finance.live_url, 'https://finance.eden.net.ng/')
        # Admin edits survive a second run without --update
        finance.tagline = 'Edited'
        finance.save()
        call_command('load_portfolio', stdout=open('/dev/null', 'w'))
        finance.refresh_from_db()
        self.assertEqual(finance.tagline, 'Edited')
        # A missing cover is filled in without touching the text
        irms = Project.objects.get(slug='invoice-receipt-management-system')
        irms.image.delete(save=False)
        irms.tagline = 'Edited too'
        irms.save()
        call_command('load_portfolio', stdout=open('/dev/null', 'w'))
        irms.refresh_from_db()
        self.assertTrue(irms.image.name.endswith('.jpg'))
        self.assertEqual(irms.tagline, 'Edited too')
        # Each project gets its screenshots once; a rerun does not duplicate them
        for project in Project.objects.all():
            self.assertEqual(project.gallery.count(), 6)
        detail = self.client.get('/projects/eden-finance/')
        self.assertContains(detail, 'Budgets with warnings')
        for project in Project.objects.all():
            for shot in project.gallery.all():
                shot.image.delete(save=False)
            if project.image:
                project.image.delete(save=False)

    def test_old_blog_urls_redirect(self):
        self.assertRedirects(self.client.get('/blog/'), '/', status_code=301)
        self.assertRedirects(self.client.get('/blog/some-post/'), '/', status_code=301)

    def test_robots_and_sitemap(self):
        make_project()
        self.assertContains(self.client.get('/robots.txt'), 'Sitemap:')
        self.assertContains(self.client.get('/sitemap.xml'), '/projects/ledger-app/')
