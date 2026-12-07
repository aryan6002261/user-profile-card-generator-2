"""Flask application for the User Profile Card Generator."""

from __future__ import annotations

from datetime import datetime, timezone
import os
import re
from typing import Any
from urllib.parse import urlparse

from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "public", "static"),
    static_url_path="/static",
)

THEMES: dict[str, dict[str, str]] = {
    "ocean": {
        "label": "Ocean Blue",
        "banner_class": "profile-banner-ocean",
        "badge_class": "text-bg-primary",
        "accent_class": "text-primary",
        "btn_class": "btn-primary",
    },
    "indigo": {
        "label": "Royal Indigo",
        "banner_class": "profile-banner-indigo",
        "badge_class": "badge-indigo",
        "accent_class": "text-indigo",
        "btn_class": "btn-indigo",
    },
    "emerald": {
        "label": "Emerald Mint",
        "banner_class": "profile-banner-emerald",
        "badge_class": "text-bg-success",
        "accent_class": "text-success",
        "btn_class": "btn-success",
    },
    "sunset": {
        "label": "Warm Sunset",
        "banner_class": "profile-banner-sunset",
        "badge_class": "badge-sunset",
        "accent_class": "text-sunset",
        "btn_class": "btn-sunset",
    },
    "midnight": {
        "label": "Midnight Slate",
        "banner_class": "profile-banner-midnight",
        "badge_class": "text-bg-dark",
        "accent_class": "text-body",
        "btn_class": "btn-dark",
    },
}

DEFAULT_FORM_VALUES: dict[str, str] = {
    "name": "",
    "role": "",
    "bio": "",
    "image_url": "",
    "location": "",
    "website": "",
    "skills": "",
    "theme": "ocean",
}


def _collapse_whitespace(value: Any) -> str:
    """Convert raw input to a trimmed, single-line string."""
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def _clean_multiline(value: Any) -> str:
    """Trim outer whitespace while preserving intentional single spaces."""
    if value is None:
        return ""
    return re.sub(r"[ \t]+", " ", str(value).replace("\r\n", "\n")).strip()


def _validate_http_url(raw_url: str, *, auto_https: bool = False) -> tuple[str | None, str | None]:
    """Validate an http/https URL, optionally adding https:// when omitted."""
    cleaned = raw_url.strip()
    if not cleaned:
        return "", None

    if auto_https and "://" not in cleaned and not cleaned.lower().startswith(("javascript:", "data:", "vbscript:")):
        cleaned = f"https://{cleaned}"

    parsed = urlparse(cleaned)
    if parsed.scheme.lower() not in {"http", "https"}:
        return None, "URL must start with http:// or https://"
    if not parsed.netloc or ("." not in parsed.netloc and "localhost" not in parsed.netloc):
        return None, "Please enter a valid domain URL (e.g. https://example.com)"
    if len(cleaned) > 500:
        return None, "URL must be 500 characters or fewer"
    return cleaned, None


def _compute_initials(name: str) -> str:
    """Derive 1-2 uppercase initials from a display name."""
    words = [part for part in re.split(r"\s+", name.strip()) if part]
    if not words:
        return "U"
    if len(words) == 1:
        return words[0][:2].upper()
    return f"{words[0][0]}{words[-1][0]}".upper()


def _compute_handle(name: str) -> str:
    """Build a readable @handle slug from the user's name."""
    slug = re.sub(r"[^a-z0-9]+", ".", name.lower()).strip(".")
    return f"@{slug or 'profile'}"


def _normalize_skills(raw_skills: Any) -> list[str]:
    """Parse comma-separated or list skills into unique, capped tag labels."""
    if isinstance(raw_skills, list):
        candidates = [_collapse_whitespace(item) for item in raw_skills]
    else:
        candidates = [_collapse_whitespace(item) for item in str(raw_skills or "").split(",")]

    seen: set[str] = set()
    skills: list[str] = []
    for item in candidates:
        if not item:
            continue
        truncated = item[:24]
        key = truncated.lower()
        if key not in seen:
            seen.add(key)
            skills.append(truncated)
        if len(skills) >= 8:
            break
    return skills


def process_profile_payload(raw_data: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, str], dict[str, str]]:
    """Validate and enrich profile form data into a formatted card payload."""
    form_values = {
        "name": _collapse_whitespace(raw_data.get("name")),
        "role": _collapse_whitespace(raw_data.get("role")),
        "bio": _clean_multiline(raw_data.get("bio")),
        "image_url": _collapse_whitespace(raw_data.get("image_url")),
        "location": _collapse_whitespace(raw_data.get("location")),
        "website": _collapse_whitespace(raw_data.get("website")),
        "skills": _collapse_whitespace(
            ", ".join(raw_data.get("skills"))
            if isinstance(raw_data.get("skills"), list)
            else raw_data.get("skills")
        ),
        "theme": _collapse_whitespace(raw_data.get("theme") or "ocean").lower(),
    }

    errors: dict[str, str] = {}

    if not form_values["name"]:
        errors["name"] = "Full name is required."
    elif len(form_values["name"]) < 2 or len(form_values["name"]) > 80:
        errors["name"] = "Full name must be between 2 and 80 characters."

    if len(form_values["role"]) > 80:
        errors["role"] = "Role or title must be 80 characters or fewer."

    if not form_values["bio"]:
        errors["bio"] = "Bio is required."
    elif len(form_values["bio"]) < 5 or len(form_values["bio"]) > 350:
        errors["bio"] = "Bio must be between 5 and 350 characters."

    if len(form_values["location"]) > 80:
        errors["location"] = "Location must be 80 characters or fewer."

    normalized_image_url, image_err = _validate_http_url(form_values["image_url"], auto_https=False)
    if image_err:
        errors["image_url"] = image_err

    normalized_website, website_err = _validate_http_url(form_values["website"], auto_https=True)
    if website_err:
        errors["website"] = website_err

    theme_key = form_values["theme"] if form_values["theme"] in THEMES else "ocean"
    form_values["theme"] = theme_key

    if errors:
        return None, errors, form_values

    skills_list = _normalize_skills(raw_data.get("skills"))
    website_label = ""
    if normalized_website:
        parsed_site = urlparse(normalized_website)
        path = parsed_site.path.rstrip("/")
        website_label = f"{parsed_site.netloc}{path}"

    now_utc = datetime.now(timezone.utc)
    profile: dict[str, Any] = {
        "name": form_values["name"],
        "role": form_values["role"] or "Community Member",
        "handle": _compute_handle(form_values["name"]),
        "initials": _compute_initials(form_values["name"]),
        "bio": form_values["bio"],
        "bio_words": len(form_values["bio"].split()),
        "bio_chars": len(form_values["bio"]),
        "image_url": normalized_image_url or "",
        "location": form_values["location"],
        "website": normalized_website or "",
        "website_label": website_label,
        "skills": skills_list,
        "theme": theme_key,
        "theme_meta": THEMES[theme_key],
        "generated_at": now_utc.strftime("%b %d, %Y at %H:%M UTC"),
    }
    return profile, {}, form_values


@app.route("/", methods=["GET", "POST"])
def index() -> tuple[str, int] | str:
    """Render the form UI and handle standard HTML POST submissions."""
    if request.method == "POST":
        profile, errors, form_values = process_profile_payload(request.form.to_dict())
        status_code = 400 if errors else 200
        return (
            render_template(
                "index.html",
                profile=profile,
                errors=errors,
                form_values=form_values,
                themes=THEMES,
                submitted=True,
            ),
            status_code,
        )

    return render_template(
        "index.html",
        profile=None,
        errors={},
        form_values=DEFAULT_FORM_VALUES,
        themes=THEMES,
        submitted=False,
    )


@app.route("/api/profile", methods=["POST"])
def create_profile_card() -> tuple[Any, int]:
    """Process POSTed JSON or form data and return formatted profile card data + HTML."""
    payload = request.get_json(silent=True)
    if payload is None:
        payload = request.form.to_dict()
    if not isinstance(payload, dict):
        return jsonify({"ok": False, "errors": {"_form": "Invalid request payload."}}), 400

    profile, errors, form_values = process_profile_payload(payload)
    if errors or profile is None:
        return jsonify({"ok": False, "errors": errors, "form_values": form_values}), 400

    card_html = render_template("_profile_card.html", profile=profile)
    return jsonify({"ok": True, "profile": profile, "card_html": card_html}), 200


@app.route("/api/health", methods=["GET"])
def health_check() -> tuple[Any, int]:
    """Health check endpoint for monitoring and deployment verification."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
