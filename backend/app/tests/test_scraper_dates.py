from datetime import datetime

from app.scrapers.date_utils import parse_date
from app.scrapers.html import bceao, free_work, marches_publics, wuripay
from app.scrapers.normalizer import normalize_document


class FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        return None


def test_parse_date_formats():
    assert parse_date("10/12/2026") == datetime(2026, 12, 10)
    assert parse_date("2026-02-25T12:00:00Z") == datetime(2026, 2, 25, 12, 0)
    assert parse_date("20 March 2026") == datetime(2026, 3, 20)
    assert parse_date("") is None
    assert parse_date("pas une date") is None


def test_normalize_document_keeps_dates_and_removes_em_dash():
    doc = normalize_document({
        "title": "Titre \u2014 test",
        "original_url": "https://x.com",
        "source": "s",
        "content": "c",
        "publication_date": "10/12/2026",
        "deadline": "19/01/2027",
    })
    assert doc["title"] == "Titre - test"
    assert doc["publication_date"] == datetime(2026, 12, 10)
    assert doc["deadline"] == datetime(2027, 1, 19)


def test_free_work_extracts_publication_date(monkeypatch):
    list_html = """
    <div class="p-4">
      <a href="/fr/tech-it/job-mission/data/offre">Offre test</a>
      <time>10/12/2026</time>
    </div>
    """
    detail_html = "<html><body>Publiée le 10/12/2026 - detail</body></html>"
    monkeypatch.setattr(free_work.httpx, "get", lambda url, **kw: FakeResponse(list_html if "jobs" in url else detail_html))
    items = free_work.FreeWorkScraper().fetch()
    assert len(items) == 1
    assert items[0]["publication_date"] == datetime(2026, 12, 10)
    assert items[0]["deadline"] is None


def test_marches_publics_extracts_publication_and_deadline(monkeypatch):
    list_html = """
    <div class="card">
      <h3><a href="/appel-offre/idf/2464899">Infogerance</a></h3>
      <div>Publié le <div>10/12/2026</div></div>
      <div>Clôture <div>19/01/2027</div></div>
    </div>
    """
    monkeypatch.setattr(marches_publics.httpx, "get", lambda url, **kw: FakeResponse(list_html))
    items = marches_publics.MarchesPublicsScraper().fetch()
    assert len(items) == 1
    assert items[0]["publication_date"] == datetime(2026, 12, 10)
    assert items[0]["deadline"] == datetime(2027, 1, 19)


def test_bceao_extracts_dates_from_time_tags(monkeypatch):
    list_html = """
    <div class="itemDoc">
      <a href="https://www.bceao.int/en/appels-offres/notice-1">
        <span class="infoFile">Publié le <time datetime="2026-02-25T12:00:00Z">25 February 2026</time></span>
        <span class="descFile">
          <span class="subTtr">Date limite le <time datetime="2026-03-20T12:00:00Z">20 March 2026</time></span>
          <span class="ttr">General procurement notice</span>
        </span>
      </a>
    </div>
    """
    monkeypatch.setattr(bceao.httpx, "get", lambda url, **kw: FakeResponse(list_html if "appels_offres" in url and "notice-1" not in url else "<html></html>"))
    items = bceao.BceaOScraper().fetch()
    assert len(items) == 1
    assert items[0]["title"] == "General procurement notice"
    assert items[0]["publication_date"] == datetime(2026, 2, 25, 12, 0)
    assert items[0]["deadline"] == datetime(2026, 3, 20, 12, 0)


def test_wuripay_extracts_dates_when_visible(monkeypatch):
    list_html = '<a href="/marches-publics/benin/ao/offre-1">Marche public</a>'
    detail_html = "Date de clôture 15/03/2027 Publié le 01/02/2027"
    monkeypatch.setattr(wuripay.httpx, "get", lambda url, **kw: FakeResponse(list_html if "/it" in url else detail_html))
    items = wuripay.WuriPayScraper().fetch()
    assert len(items) == 1
    assert items[0]["publication_date"] == datetime(2027, 2, 1)
    assert items[0]["deadline"] == datetime(2027, 3, 15)


def test_marches_publics_fetch_extracts_detail_content(monkeypatch):
    list_html = """
    <div class="card">
      <h3><a href="/appel-offre/idf/2464899">Infogerance</a></h3>
      <div>Publié le <div>10/12/2026</div></div>
      <div>Clôture <div>19/01/2027</div></div>
    </div>
    """
    detail_html = """
    <html><body>
      <div class="content">
        <h2>Avis de marché</h2>
        <p>Nom officiel : Centre Hospitalier de Test. Cette mission porte sur un audit complet de cybersecurite et la securisation des reseaux techniques.</p>
        <p>Date limite de réception des offres : 19/01/2027</p>
      </div>
    </body></html>
    """
    monkeypatch.setattr(
        marches_publics.httpx,
        "get",
        lambda url, **kw: FakeResponse(list_html if "theme" in url else detail_html),
    )
    items = marches_publics.MarchesPublicsScraper().fetch()
    assert len(items) == 1
    assert "Centre Hospitalier de Test" in items[0]["content"]
    assert items[0]["content"] != items[0]["title"]
    assert items[0]["publication_date"] == datetime(2026, 12, 10)
    assert items[0]["deadline"] == datetime(2027, 1, 19)


def test_marches_publics_extract_content_skips_scripts():
    from bs4 import BeautifulSoup
    html = """
    <html><body><div class="content">
      <script>alert('x')</script>
      <p>Description de la mission d'audit.</p>
      <p>Deuxieme paragraphe utile.</p>
    </div></body></html>
    """
    content = marches_publics.MarchesPublicsScraper._extract_content(BeautifulSoup(html, "html.parser"))
    assert "alert" not in content
    assert "Description de la mission" in content
