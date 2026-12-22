# femiayeyemi.com

Portfolio site for Femi Ayeyemi, software developer and solutions builder.

Django, with hand-written CSS (no front-end build step), WhiteNoise for static files, Gunicorn, and MySQL in production (SQLite locally).

## Content

Manage content in the admin at `/manage/`:

- **Projects** appear on the homepage (if *featured*), at `/projects/`, and on their own page at `/projects/<slug>/`. Each project has:
  - a problem, solution, features and highlights (one per line);
  - a status (Live, Live demo, In use (private), In development);
  - a live or demo link with its own button text and a note;
  - a cover screenshot (1440×900 works best);
  - a gallery of extra screenshots with captions.

  The "Projects" nav link appears once at least one project is published.
- **Testimonials**: the section appears only when at least one is published.
- **Enquiries**: every contact-form submission is saved here, even if the notification email fails. Tick *handled* once you've replied.

To load the starting portfolio (EdenVTU, the Invoice and Receipt Management System and Eden Finance), with text taken from each project's docs and cover screenshots from `website/portfolio_seed/`, run:

```bash
python manage.py load_portfolio            # adds missing projects, leaves edited ones alone
python manage.py load_portfolio --update   # resets them to the text in the command
```

The rest of the homepage copy lives in `website/templates/website/home.html`.

Put a portrait at `website/static/website/img/profile.jpg` (about 960×1120, 6:7). Until then, the About section shows an "FA" monogram.

## Local development

```bash
python3 -m venv venv
venv/bin/pip install -r requirements.txt   # mysqlclient is only needed if you use MySQL locally
echo "DEBUG=True" > .env
venv/bin/python manage.py migrate
venv/bin/python manage.py createcachetable
venv/bin/python manage.py createsuperuser
venv/bin/python manage.py runserver
```

Run the tests with `venv/bin/python manage.py test website`.

With no Turnstile keys set, the spam check is skipped. With `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend` in `.env`, emails print to the terminal.

## Deploying to the server

1. Copy `.env.example` to `.env` on the server and fill it in. You need both Turnstile keys (site key and secret) from the Cloudflare dashboard.
2. Start from a fresh database. The old blog and portfolio tables aren't used by this version. Back up first if you want to keep anything:
   ```bash
   mysqldump -u <user> -p <db_name> > ~/faymol-backup-$(date +%F).sql
   mysql -u <user> -p -e "DROP DATABASE <db_name>; CREATE DATABASE <db_name> CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
   ```
3. Install and build:
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py createcachetable
   python manage.py createsuperuser
   python manage.py load_portfolio
   python manage.py collectstatic --noinput
   ```
4. Restart Gunicorn, e.g. `sudo systemctl restart gunicorn`.
5. nginx must:
   - pass `X-Forwarded-Proto` (`proxy_set_header X-Forwarded-Proto $scheme;`) so Django knows requests arrived over HTTPS;
   - serve `/media/` from the project's `media/` folder (project screenshots).

   Static files are served by WhiteNoise, so nginx needs no `/static/` rule.

The admin has moved from `/admin/` to `/manage/`. Old `/blog/` links redirect to the homepage.
