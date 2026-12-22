from django.db import models
from django.urls import reverse


class Project(models.Model):
    """A portfolio project: what problem it solves, how, and where to see it."""

    STATUS_LIVE = 'live'
    STATUS_DEMO = 'demo'
    STATUS_PRIVATE = 'private'
    STATUS_BUILDING = 'building'
    STATUS_CHOICES = [
        (STATUS_LIVE, 'Live'),
        (STATUS_DEMO, 'Live demo'),
        (STATUS_PRIVATE, 'In use (private)'),
        (STATUS_BUILDING, 'In development'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    tagline = models.CharField(
        max_length=200, help_text='One line, shown under the title, e.g. "Digital services and payments platform".')
    category = models.CharField(
        max_length=100, help_text='Short label, e.g. "Fintech", "Business software", "Personal finance".')
    summary = models.CharField(
        max_length=320, help_text='Two sentences for the project card: the problem and what you built.')
    problem = models.TextField(help_text='The problem the project solves, and for whom.')
    solution = models.TextField(help_text='What you built and how it solves the problem.')
    features = models.TextField(
        blank=True, help_text='Key features, one per line.')
    highlights = models.TextField(
        blank=True, help_text='Results, numbers or engineering highlights, one per line.')
    role = models.CharField(
        max_length=200, blank=True, help_text='Your role, e.g. "Sole developer: design, build and deployment".')
    technologies = models.CharField(
        max_length=300, blank=True, help_text='Comma separated, e.g. "Python, Django, PostgreSQL".')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_LIVE)
    live_url = models.URLField(blank=True, help_text='Public site or live demo.')
    live_label = models.CharField(
        max_length=60, blank=True, help_text='Button text for the link, e.g. "Try the live demo". Defaults to "Visit site".')
    demo_note = models.CharField(
        max_length=250, blank=True, help_text='Shown under the button, e.g. how the demo works or "Demo available on request".')
    repo_url = models.URLField(blank=True, help_text='Only for public repositories.')
    image = models.ImageField(upload_to='projects/', blank=True, help_text='Cover screenshot, ideally 1440×900.')

    is_featured = models.BooleanField(default=True, help_text='Show on the homepage.')
    is_published = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers appear first.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('website:project', args=[self.slug])

    @staticmethod
    def _lines(text):
        return [line.strip(' -•\t') for line in text.splitlines() if line.strip(' -•\t')]

    @property
    def feature_list(self):
        return self._lines(self.features)

    @property
    def highlight_list(self):
        return self._lines(self.highlights)

    @property
    def technology_list(self):
        return [t.strip() for t in self.technologies.split(',') if t.strip()]

    @property
    def link_label(self):
        if self.live_label:
            return self.live_label
        return 'Try the live demo' if self.status == self.STATUS_DEMO else 'Visit site'


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='projects/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.caption or f'Screenshot for {self.project}'


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100, blank=True)
    organisation = models.CharField(max_length=150, blank=True)
    quote = models.TextField()
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.name}{" — " + self.organisation if self.organisation else ""}'


class Enquiry(models.Model):
    """Every contact-form submission is stored, so a lead is never lost to an email failure."""

    PROJECT_TYPES = [
        ('website', 'A website'),
        ('web-app', 'A web application or platform'),
        ('business', 'Business software (invoicing, records, internal tools)'),
        ('finance', 'Financial or payments software'),
        ('data', 'Data analytics, dashboards or reports'),
        ('education', 'An educational solution'),
        ('automation', 'Automating a manual process'),
        ('existing', 'Improving or fixing existing software'),
        ('other', 'Something else'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField()
    organisation = models.CharField(max_length=150, blank=True)
    project_type = models.CharField(max_length=30, choices=PROJECT_TYPES, default='other')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    email_sent = models.BooleanField(default=False)
    handled = models.BooleanField(default=False, help_text='Tick once you have replied.')

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'enquiries'

    def __str__(self):
        return f'{self.name} <{self.email}> — {self.created_at:%Y-%m-%d}'
