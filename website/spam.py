"""Spam protection for the contact form: Cloudflare Turnstile plus a per-IP rate limit."""

import json
import logging
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

TURNSTILE_VERIFY_URL = 'https://challenges.cloudflare.com/turnstile/v0/siteverify'
RATE_LIMIT_MAX = 3            # submissions allowed...
RATE_LIMIT_WINDOW = 60 * 15   # ...per 15 minutes, per IP address


def client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def verify_turnstile(token, ip=''):
    """Return True if Cloudflare accepts the token. Skipped when no secret is configured."""
    secret = settings.TURNSTILE_SECRET_KEY
    if not secret:
        return True
    if not token:
        return False
    payload = urllib.parse.urlencode({
        'secret': secret,
        'response': token,
        'remoteip': ip,
    }).encode()
    try:
        with urllib.request.urlopen(TURNSTILE_VERIFY_URL, data=payload, timeout=8) as response:
            result = json.loads(response.read())
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        logger.warning('Turnstile verification failed to complete: %s', exc)
        return False
    return bool(result.get('success'))


def rate_limited(ip):
    """Count this attempt and return True if the IP is over the limit."""
    key = f'enquiry-rate:{ip}'
    cache.add(key, 0, RATE_LIMIT_WINDOW)
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, RATE_LIMIT_WINDOW)
        count = 1
    return count > RATE_LIMIT_MAX
