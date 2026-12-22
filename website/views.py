import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET

from .forms import EnquiryForm
from .models import Project, Testimonial
from .spam import client_ip, rate_limited, verify_turnstile

logger = logging.getLogger(__name__)

SENT_MESSAGE = "Thanks, your message is on its way. I'll reply within two working days."


def home(request):
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        contact_url = reverse('website:home') + '#contact'

        # Bots that fill the hidden field get the same reply as people, and nothing is sent.
        if form.is_bot():
            messages.success(request, SENT_MESSAGE)
            return redirect(contact_url)

        ip = client_ip(request)
        if rate_limited(ip):
            form.add_error(None, 'Too many messages from your connection. Please try again later, '
                                 'or email me directly.')
        elif not verify_turnstile(request.POST.get('cf-turnstile-response', ''), ip):
            form.add_error(None, 'The security check did not complete. Please try again.')
        elif form.is_valid():
            enquiry = form.save()
            enquiry.email_sent = _notify(enquiry)
            enquiry.save(update_fields=['email_sent'])
            messages.success(request, SENT_MESSAGE)
            return redirect(contact_url)
    else:
        form = EnquiryForm()

    context = {
        'form': form,
        'projects': Project.objects.filter(is_published=True, is_featured=True)[:6],
        'project_count': Project.objects.filter(is_published=True).count(),
        'testimonials': Testimonial.objects.filter(is_published=True),
    }
    return render(request, 'website/home.html', context)


def _notify(enquiry):
    body = (
        f'Name: {enquiry.name}\n'
        f'Email: {enquiry.email}\n'
        f'Company: {enquiry.organisation or "-"}\n'
        f'Needs help with: {enquiry.get_project_type_display()}\n\n'
        f'{enquiry.message}\n'
    )
    email = EmailMessage(
        subject=f'New enquiry from {enquiry.name}',
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[settings.CONTACT_RECIPIENT],
        reply_to=[enquiry.email],
    )
    try:
        email.send(fail_silently=False)
        return True
    except Exception:  # the enquiry is already saved; log and carry on
        logger.exception('Could not send notification for enquiry %s', enquiry.pk)
        return False


def project_list(request):
    projects = Project.objects.filter(is_published=True)
    return render(request, 'website/project_list.html', {'projects': projects})


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_published=True)
    others = Project.objects.filter(is_published=True).exclude(pk=project.pk)[:3]
    return render(request, 'website/project_detail.html', {'project': project, 'others': others})


@require_GET
def robots_txt(request):
    lines = [
        'User-agent: *',
        'Disallow: /manage/',
        f'Sitemap: {settings.SITE_URL}/sitemap.xml',
    ]
    return HttpResponse('\n'.join(lines) + '\n', content_type='text/plain')
