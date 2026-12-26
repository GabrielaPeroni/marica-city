<div align="center">

# MaricaCity

**A multilingual tourism guide for Maricá, on the coast of Rio de Janeiro, Brazil.**

Visitors browse places and events in three languages. The community suggests new
places, and moderators decide what goes live.

[![PR Checks](https://github.com/GabrielaPeroni/marica-city/actions/workflows/pr-checks.yml/badge.svg?branch=main)](https://github.com/GabrielaPeroni/marica-city/actions/workflows/pr-checks.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Django 5.2](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com)
[![MIT License](https://img.shields.io/badge/License-MIT-lightgrey)](./LICENSE)

**[Live site](https://marica-city.vercel.app)** · [Documentation](#documentation) · [Português](./README.pt-BR.md)

<a href="https://marica-city.vercel.app"><img src="docs/screenshots/landing.webp" alt="MaricaCity landing page" width="100%"></a>

</div>

## About

MaricaCity is a full-stack Django application, designed and developed by
[Gabriela Peroni](https://github.com/GabrielaPeroni), from the database to the
interface. It began as an academic project
([version 1](https://github.com/GabrielaPeroni/Marica-City-v1)). This second version
is a complete rewrite focused on code structure, testing, deployment and front-end
quality.

## Features

- **Moderated submissions.** Members submit places with photos. Moderators approve,
  reject or request changes, and every decision is kept as history.
- **Reviews and favorites.** One rating per member and place. Favorites update
  instantly and sync with the server in the background.
- **Event crawler.** Reads the city government's public posts, extracts dates and
  venues, and queues them for staff to review before publishing.
- **Three languages.** Portuguese, English and Spanish, for both the interface and the
  content. DeepL translations are stored, so page views never wait on an external API.
- **Verified accounts.** A 6-digit email code confirms each sign-up and password reset.
- **Admin dashboard.** Approval queue, event triage, user roles and weekly trends.

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/explore.webp" alt="Explore page with search, sorting and category filters"></td>
    <td width="50%"><img src="docs/screenshots/place-detail.webp" alt="Place page with description, rating and reviews"></td>
  </tr>
  <tr>
    <td align="center">Explore places</td>
    <td align="center">Place details and reviews</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/events.webp" alt="Events page with event cards"></td>
    <td width="50%"><img src="docs/screenshots/moderation.webp" alt="Admin dashboard listing places pending approval"></td>
  </tr>
  <tr>
    <td align="center">Events</td>
    <td align="center">Moderation dashboard</td>
  </tr>
</table>

## Tech stack

| Area           | Technologies                                                       |
| -------------- | ------------------------------------------------------------------ |
| Backend        | Python, Django 5.2, PostgreSQL, Redis                              |
| Frontend       | Django templates, Tailwind CSS 4, JavaScript, Leaflet              |
| Infrastructure | Vercel, Neon, Upstash, Cloudflare R2, Docker                       |
| Quality        | GitHub Actions, CodeQL, Lighthouse CI, Playwright, Black, Prettier |

## Architecture

```mermaid
flowchart LR
    Browser --> App["Django on Vercel"]
    Browser --> R2[("Cloudflare R2<br>photos")]
    App --> DB[("PostgreSQL<br>Neon")]
    App --> Cache[("Redis<br>Upstash")]
    App --> R2
    Cron["Daily cron"] --> App
    App --> City["City portal<br>events"]
    App --> DeepL["DeepL<br>translations"]
```

Pages are rendered on the server, with small scripts for maps, favorites and forms. The
code is split into four Django apps, `core`, `accounts`, `explore` and `news`, each with
its own models, views and tests.

## Quality

GitHub Actions runs these checks on every pull request:

- the automated test suite on PostgreSQL, with at least 80% code coverage
- browser checks for failed requests, console errors and repeated calls
- a production container build with smoke tests
- Lighthouse minimums of 95 for accessibility, best practices and SEO, and 85 for
  performance
- linting, a dependency audit and CodeQL security analysis

## Getting started

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/GabrielaPeroni/marica-city.git
cd marica-city
uv sync
cp .env.example .env
uv run python manage.py migrate
uv run python manage.py load_demo_data
uv run python manage.py runserver
```

Open http://localhost:8000. Run the tests with `uv run python manage.py test apps`.
To
test sign-up locally, start the mail catcher with `docker compose up mailhog`. Docker and
CSS build instructions are in the [contributing guide](./docs/CONTRIBUTING.md).

## Documentation

- [Project structure](./docs/STRUCTURE.md) (Portuguese)
- [Data operations](./docs/CRUD.md) (Portuguese)
- [Contributing](./docs/CONTRIBUTING.md) (Portuguese)
- [Deployment](./docs/DEPLOYMENT.md)
- [Changelog](./CHANGELOG.md)

## License

Code is available under the [MIT License](./LICENSE). Photos come from Wikimedia Commons
and contributors, credited on the site.
