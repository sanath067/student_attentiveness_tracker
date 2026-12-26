import re
from urllib.parse import urlparse


def is_meet_class(url):
    """Check if a URL is a Google Meet call, e.g. https://meet.google.com/abc-defg-hij"""
    parsed = urlparse(url)
    return parsed.hostname == 'meet.google.com' and \
        re.match(r'/([a-z]{3}-[a-z]{4}-[a-z]{3}|lookup/[^/]+)/?$', parsed.path) is not None
