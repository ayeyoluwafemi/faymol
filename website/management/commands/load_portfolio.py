"""
Load the starting portfolio projects.

    python manage.py load_portfolio            # add any that are missing
    python manage.py load_portfolio --update   # also overwrite existing ones with this text

Projects edited in the admin are left alone unless --update is given. A missing
cover or an empty screenshot gallery is filled in either way.
Screenshots use fictional sample data, captured from each app running locally.
Facts come from each project's README, docs and live site.
"""

from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Project, ProjectImage

SEED_DIR = Path(__file__).resolve().parents[2] / 'portfolio_seed'

# Screenshots per project: folder under portfolio_seed/gallery/, then (file, caption).
GALLERIES = {
    'edenvtu': ('edenvtu', [
        ('1-dashboard.jpg', 'Customer dashboard: wallet balance, quick services and recent activity'),
        ('2-airtime.jpg', 'Airtime top-up for MTN, Glo, Airtel and 9mobile'),
        ('3-data.jpg', 'SME data bundles, priced from the plan list'),
        ('4-electricity.jpg', 'Electricity tokens, with meter verification before payment'),
        ('5-cac.jpg', 'CAC business name registration, paid from the wallet'),
        ('6-history.jpg', 'Full transaction history across funding, data, airtime and bills'),
    ]),
    'invoice-receipt-management-system': ('irms', [
        ('1-dashboard.jpg', 'Business dashboard: invoiced, received, outstanding and overdue'),
        ('2-invoices.jpg', 'Invoice list with draft, issued, paid and overdue status'),
        ('3-invoice.jpg', 'Invoice record with line items, payments and balance due'),
        ('4-receipt.jpg', 'Receipt issued automatically for each payment'),
        ('5-analytics.jpg', 'Invoice analytics and receivables aging'),
        ('6-outstanding.jpg', 'Outstanding invoices report, exportable to PDF, Excel and CSV'),
    ]),
    'eden-finance': ('eden-finance', [
        ('1-dashboard.jpg', 'Personal finance dashboard: income, spending and net worth'),
        ('2-charts.jpg', 'Monthly income and expenses, top spending categories and income sources'),
        ('3-transactions.jpg', 'Transactions, searchable by account, category and type'),
        ('4-budgets.jpg', 'Budgets with warnings as spending nears the limit'),
        ('5-cash-flow.jpg', 'Cash flow statement with monthly savings rate'),
        ('6-net-worth.jpg', 'Net worth statement at market and book value'),
    ]),
}

PROJECTS = [
    {
        'slug': 'edenvtu',
        'cover': 'edenvtu.jpg',
        'order': 1,
        'title': 'EdenVTU',
        'tagline': 'Digital services and payments platform',
        'category': 'Fintech',
        'summary': (
            'A live platform where customers fund a wallet and instantly buy airtime, data, electricity '
            'tokens and cable TV subscriptions, and register businesses with the CAC, all from one account.'
        ),
        'problem': (
            'Buying airtime and data, paying electricity and cable TV bills, and registering a business usually '
            'means juggling different apps, agents and payment steps, with no single record of what was paid '
            'and whether it was delivered.\n\n'
            'Every failed or delayed transaction costs the customer money and trust.'
        ),
        'solution': (
            'EdenVTU brings these services together in one secure account. Customers fund a wallet through '
            'integrated payment gateways, then buy services that are delivered automatically through '
            'integrated service provider APIs. Every purchase and wallet movement is recorded, so customers and administrators can '
            'see exactly what happened.\n\n'
            'The platform also handles business name and company registration with the Corporate Affairs '
            'Commission (CAC), paid from the wallet or by bank transfer.'
        ),
        'features': '\n'.join([
            'Wallet funding by bank transfer to a dedicated PayVessel virtual account',
            'Instant airtime for MTN, Glo, Airtel and 9mobile',
            'SME, gifting and corporate data bundles',
            'Prepaid and postpaid electricity tokens',
            'DSTV, GOtv and StarTimes subscriptions',
            'CAC business name and company registration',
            'Full transaction history, including failed transactions',
            'Responsive design for phone and desktop',
        ]),
        'highlights': '\n'.join([
            'In production, handling real customer payments',
            'Automated delivery through provider API integrations, with automatic refunds when a purchase fails',
            'Modular Django architecture: separate apps for airtime, data, bills, payments and the wallet',
            'Deployed on Nginx and Gunicorn with MySQL',
        ]),
        'technologies': 'Python, Django, MySQL, JavaScript, Bootstrap, REST API integrations, PayVessel, Nginx, Gunicorn',
        'status': Project.STATUS_LIVE,
        'live_url': 'https://edenvtu.com.ng/',
        'live_label': 'Visit EdenVTU',
        'demo_note': 'Live in Nigeria. Create a free account to use the platform.',
    },
    {
        'slug': 'invoice-receipt-management-system',
        'cover': 'irms.jpg',
        'order': 2,
        'title': 'Invoice and Receipt Management System',
        'tagline': 'Invoicing, payments and receipts for growing businesses',
        'category': 'Business software',
        'summary': (
            'A standalone system for creating invoices, recording payments and issuing professional PDF '
            'receipts, with several companies, team roles and a full audit trail under one account.'
        ),
        'problem': (
            'Small and growing businesses often write invoices in word processors or spreadsheets, track '
            'payments by hand, and have no reliable link between an invoice, the payment received and the '
            'receipt issued.\n\n'
            'Once several companies or staff members are involved, it becomes hard to control who can see '
            'and change what, and to prove what happened later.'
        ),
        'solution': (
            'The system gives each business one place to manage customers, products, invoices, payments and '
            'receipts. A receipt is issued for every recorded payment, and documents are produced as '
            'professional PDFs.\n\n'
            'One account can run several companies, each with its own team and roles, and every change is '
            'written to an append-only audit trail. Each user also gets a private personal finance area that '
            'no one else can see.'
        ),
        'features': '\n'.join([
            'Invoices with line items, taxes and a numbering workflow',
            'Payment recording and reversal, with a receipt for each payment',
            'Professional PDF invoices and receipts',
            'Several companies under one account, with quick switching',
            'Team invitations and roles: admin, accountant, staff and read-only',
            'Customer records and a product and service catalogue',
            'Dashboard with charts, and reports exported to PDF, Excel and CSV',
            'Append-only audit trail of every change',
            'A private personal finance area for each user',
        ]),
        'highlights': '\n'.join([
            '1,034 automated tests, passing on both SQLite and PostgreSQL',
            "Database-level safeguards stop one company's records referencing another's, even if application code is bypassed",
            'Permissions checked independently in views, forms and services',
            'Release checked with a browser crawl of 601 pages at four screen widths',
        ]),
        'technologies': 'Python, Django 5.2, PostgreSQL, Bootstrap 5, WeasyPrint, Pillow',
        'status': Project.STATUS_PRIVATE,
        'live_url': '',
        'live_label': '',
        'demo_note': 'A private business system. A guided demo is available on request.',
    },
    {
        'slug': 'eden-finance',
        'cover': 'eden-finance.jpg',
        'order': 3,
        'title': 'Eden Finance',
        'tagline': 'Personal finance with the rigour of real accounting',
        'category': 'Personal finance',
        'summary': (
            'A self-hostable personal finance app built on a real double-entry ledger, so every naira is '
            'accounted for and your history always adds up. Try it instantly in a private demo sandbox.'
        ),
        'problem': (
            'Most budgeting apps let you edit or delete past entries, so balances quietly drift away from '
            'reality and there is no record of what changed.\n\n'
            'People who want their household money tracked properly also need that data to stay private.'
        ),
        'solution': (
            'Eden Finance records every movement of money as a balanced double-entry transaction. Entries are '
            'never edited or deleted: mistakes are fixed with a reversal or a correction linked to the '
            'original, so the history always adds up.\n\n'
            "It covers accounts and reconciliation, assets, liabilities and net worth, budgets, goals and "
            "reports. Each user's records are private to them, even from site administrators."
        ),
        'features': '\n'.join([
            'Income, expenses with category splits, transfers and refunds',
            'Immutable entries with reversals and corrections',
            'Statement reconciliation, to the kobo',
            'Assets, liabilities and net worth over time',
            'Budgets, savings goals, and recurring expected income and bills',
            'Reports exported to PDF, Excel and CSV',
            'Secure attachments for statements and receipts',
            'Multiple currencies',
        ]),
        'highlights': '\n'.join([
            'One-click demo: a private sandbox with six months of sample data, deleted automatically after two hours',
            "Per-user isolation: another user's records return \"not found\", even for administrators",
            'PostgreSQL triggers refuse unbalanced transactions and edits to posted entries',
            'Self-hostable on your own server',
        ]),
        'technologies': 'Python, Django, PostgreSQL, Bootstrap 5, Chart.js, WeasyPrint',
        'status': Project.STATUS_DEMO,
        'live_url': 'https://finance.eden.net.ng/',
        'live_label': 'Try the live demo',
        'demo_note': 'One click opens a private sandbox with six months of sample finances. It is deleted automatically after two hours.',
    },
]


class Command(BaseCommand):
    help = 'Load the starting portfolio projects (EdenVTU, the invoice system and Eden Finance).'

    def add_arguments(self, parser):
        parser.add_argument('--update', action='store_true',
                            help='Overwrite existing projects with the text in this command.')

    def handle(self, *args, **options):
        for data in PROJECTS:
            data = dict(data)
            slug, cover = data.pop('slug'), data.pop('cover')
            project = Project.objects.filter(slug=slug).first()

            if project and not options['update']:
                if cover and not project.image:
                    self._attach_cover(project, cover)
                    project.save(update_fields=['image'])
                    self.stdout.write(self.style.SUCCESS(f'Added cover: {project.title}'))
                else:
                    self.stdout.write(f'Kept existing: {project.title}')
                self._attach_gallery(project)
                continue

            created = project is None
            project = project or Project(slug=slug)
            for field, value in data.items():
                setattr(project, field, value)
            project.is_published = True
            project.is_featured = True

            if cover and not project.image:
                self._attach_cover(project, cover)
            project.save()
            self.stdout.write(self.style.SUCCESS(f'{"Added" if created else "Updated"}: {project.title}'))
            self._attach_gallery(project)

    @staticmethod
    def _attach_cover(project, cover):
        with open(SEED_DIR / cover, 'rb') as fh:
            project.image.save(cover, File(fh), save=False)

    def _attach_gallery(self, project):
        """Add the seed screenshots, only if the project has none yet."""
        if project.slug not in GALLERIES or project.gallery.exists():
            return
        folder, shots = GALLERIES[project.slug]
        for order, (filename, caption) in enumerate(shots, start=1):
            shot = ProjectImage(project=project, caption=caption, order=order)
            with open(SEED_DIR / 'gallery' / folder / filename, 'rb') as fh:
                shot.image.save(f'{project.slug}-{filename}', File(fh), save=False)
            shot.save()
        self.stdout.write(self.style.SUCCESS(f'Added {len(shots)} screenshots: {project.title}'))
