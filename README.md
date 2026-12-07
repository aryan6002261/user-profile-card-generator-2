# User Profile Card Generator

A Bootstrap 5 form-based web application powered by Flask where users input profile details (`name`, `bio`, `image_url`, and optional metadata). The backend validates and enriches the submitted data via `POST` requests and returns a formatted profile card to the frontend.

## Project Structure

```text
user-profile-card-generator/
├── public/
│   └── static/
│       ├── css/style.css     # Custom Bootstrap 5 theme banners & card styles
│       └── js/app.js         # Progressive enhancement POST fetch & UI handlers
├── templates/
│   ├── _profile_card.html    # Server-rendered Bootstrap profile card partial
│   └── index.html            # Main form & preview page
├── tests/
│   └── test_app.py           # Backend & POST flow tests
├── app.py                    # Flask WSGI entrypoint for Vercel & local dev
├── requirements.txt          # Python dependencies
└── vercel.json               # Vercel Flask framework configuration
```

## Endpoints

- `GET /` — Renders the Bootstrap 5 profile form and preview shell.
- `POST /` — Accepts standard HTML form submissions, processes the data, and re-renders the page with the formatted profile card (or field validation errors).
- `POST /api/profile` — Accepts JSON or form-encoded `POST` requests, returns processed profile metadata plus server-rendered `card_html`.
- `GET /api/health` — Returns `{ "status": "ok" }`.

## Run Locally

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Deploy to Vercel

1. Push this repository to GitHub, GitLab, or Bitbucket.
2. Import the repository in the [Vercel Dashboard](https://vercel.com/new) (or run `vercel` with the Vercel CLI).
3. Vercel automatically detects Flask via `vercel.json` and `requirements.txt`, deploys `app.py` as the Flask entrypoint, and serves `public/static/` from its CDN.
