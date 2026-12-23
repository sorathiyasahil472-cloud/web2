"""Tests for Automated News Processing, Deduplication, URL Safety, and Admin Portal."""

from fastapi.testclient import TestClient

from app.main import app
from app.services.ai_summary_service import generate_faithful_summary
from app.services.news_automation_service import (
    compute_fingerprint,
    is_similar_headline,
    normalize_headline,
)
from app.utils.url_safety import clean_html_text, validate_external_http_url


def test_fingerprint_and_url_safety():
    fp1 = compute_fingerprint("AMC Opens Riverfront Link", "https://example.com/news/1?utm_source=rss")
    fp2 = compute_fingerprint("  AMC Opens Riverfront Link! ", "https://otherpaper.com/another-path")
    assert fp1 == fp2

    assert is_similar_headline(
        normalize_headline("Anthropic AI agents lied, cheated more than company knew, independent evaluator says"),
        normalize_headline("Anthropic AI agents lied, cheated more than company knew, independent evaluator METR finds"),
    )
    assert is_similar_headline(
        normalize_headline("WhatsApp hit with India antitrust scrutiny over blocking rival AI agents"),
        normalize_headline("WhatsApp hit with India antitrust scrutiny over its blocking of rival AI agents"),
    )
    assert not is_similar_headline(
        normalize_headline("Sabarmati Riverfront Metro Corridor Integration Opens Today"),
        normalize_headline("Surat Diamond Bourse Announces New Export Desk"),
    )

    assert validate_external_http_url("https://www.thehindu.com/rss") == "https://www.thehindu.com/rss"
    for bad in ("ftp://example.com/a", "http://127.0.0.1/feed", "http://localhost:8000/x", "http://192.168.1.5/rss"):
        try:
            validate_external_http_url(bad)
            assert False, f"Expected ValueError for {bad}"
        except ValueError:
            pass

    assert clean_html_text("<p>Hello &amp; <b>Gujarat</b></p>") == "Hello & Gujarat"


def test_faithful_summary_fallback_preserves_attribution():
    lead, paragraphs = generate_faithful_summary(
        title="GIFT City Launches AI FinTech Initiative",
        raw_summary="<p>IFSCA announced new fintech sandbox grants in Gandhinagar.</p>",
        source_name="Press Information Bureau",
        enabled=False,
    )
    assert "IFSCA announced" in lead
    assert any("Press Information Bureau" in p for p in paragraphs)


def test_admin_portal_and_automation_rbac():
    client = TestClient(app)
    res_admin = client.get("/admin")
    assert res_admin.status_code == 200
    assert "Automated News Management" in res_admin.text
    assert "loadLookups" in res_admin.text

    # Unauthenticated calls to automation endpoints must be rejected
    assert client.get("/api/v1/automation/overview").status_code == 401
    assert client.get("/api/v1/automation/sources").status_code == 401
    assert client.post("/api/v1/automation/fetch-now").status_code == 401
