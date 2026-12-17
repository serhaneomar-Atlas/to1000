"""Traduction par Claude : validation, magasin, survie au rafraîchissement du fil."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import claude_translate as ct  # noqa: E402
from news_locale import publishable  # noqa: E402


def _item(iid="a1", lang="es"):
    return {
        "id": iid, "title": "El Real Madrid gana al Getafe", "summary": "El Real Madrid venció 2-0 al Getafe en el Bernabéu.",
        "primary_source": {"lang": lang, "name": "Marca"},
        "i18n": {lang: {"title": "El Real Madrid gana al Getafe",
                        "summary": "El Real Madrid venció 2-0 al Getafe en el Bernabéu."}},
    }


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(ct, "NEWS", tmp_path / "news.json")
    monkeypatch.setattr(ct, "STORE", tmp_path / "store.json")
    monkeypatch.setattr(ct, "WORK", tmp_path / "work")
    ct.save(ct.NEWS, {"items": [_item()]})
    return tmp_path


GOOD = {
    "fr": {"title": "Le Real Madrid bat Getafe", "summary": "Le Real Madrid a battu Getafe 2-0 au Bernabéu."},
    "en": {"title": "Real Madrid beat Getafe", "summary": "Real Madrid beat Getafe 2-0 at the Bernabéu."},
    "ar": {"title": "ريال مدريد يفوز على خيتافي", "summary": "فاز ريال مدريد على خيتافي 2-0 في ملعب برنابيو."},
}


def _done(items):
    ct.save(ct.WORK / "done.json", {"items": items})


def test_prepare_liste_les_langues_manquantes(env):
    ct.cmd_prepare(10)
    todo = json.loads((ct.WORK / "todo.json").read_text(encoding="utf-8"))["items"]
    assert todo[0]["missing"] == ["fr", "en", "ar"]
    assert todo[0]["src_lang"] == "es"


def test_ingest_rend_l_article_publiable(env):
    ct.cmd_prepare(10)
    _done([{"id": "a1", "i18n": GOOD}])
    ct.cmd_ingest()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    for l in ("fr", "en", "es", "ar"):
        assert publishable(it, l), l


def test_traductions_douteuses_rejetees(env):
    ct.cmd_prepare(10)
    bad = {"fr": {"title": "El Real Madrid gana al Getafe", "summary": "El Real Madrid venció 2-0 al Getafe en el Bernabéu."},
           "ar": {"title": "Real Madrid beat Getafe", "summary": "Real Madrid beat Getafe 2-0 at home."},
           "en": {"title": "ok", "summary": "x"}}
    _done([{"id": "a1", "i18n": bad}])
    ct.cmd_ingest()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    assert not publishable(it, "fr") and not publishable(it, "ar") and not publishable(it, "en")


def test_survit_au_rafraichissement_du_fil(env):
    """news-sync reconstruit news.json chaque heure : merge doit tout remettre."""
    ct.cmd_prepare(10)
    _done([{"id": "a1", "i18n": GOOD}])
    ct.cmd_ingest()
    ct.save(ct.NEWS, {"items": [_item()]})       # fil reconstruit, traductions perdues
    assert not publishable(_item(), "fr")
    ct.cmd_merge()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    assert publishable(it, "fr") and publishable(it, "ar")


def test_article_modifie_ne_recoit_pas_l_ancienne_traduction(env):
    ct.cmd_prepare(10)
    _done([{"id": "a1", "i18n": GOOD}])
    ct.cmd_ingest()
    changed = _item()
    changed["i18n"]["es"]["summary"] = "Otro texto completamente distinto sobre el partido."
    ct.save(ct.NEWS, {"items": [changed]})
    ct.cmd_merge()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    assert not publishable(it, "fr")


def test_non_article_ecarte_et_plus_redemande(env):
    ct.cmd_prepare(10)
    _done([{"id": "a1", "skip": "direct minute par minute"}])
    ct.cmd_ingest()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    assert it["editorial"]["publish"] is False
    ct.save(ct.NEWS, {"items": [_item()]})
    ct.cmd_prepare(10)
    assert json.loads((ct.WORK / "todo.json").read_text(encoding="utf-8"))["items"] == []


# ── rédaction complète (16/12/2026) ────────────────────────────────────────
ARTICLE_ES = ("El Real Madrid venció 2-0 al Getafe en el Bernabéu con goles de Vinícius y Mbappé. "
              "El equipo blanco dominó de principio a fin y suma cinco victorias seguidas en la liga. ") * 12


def _para(lang, n):
    base = {"fr": "Le Real Madrid a dominé Getafe du début à la fin de la rencontre au stade Bernabéu ce soir-là",
            "en": "Real Madrid controlled the game against Getafe from start to finish at the Bernabéu that night",
            "es": "Los blancos controlaron el encuentro ante los azulones de principio a fin aquella noche en casa",
            "ar": "سيطر ريال مدريد على المباراة أمام خيتافي من البداية حتى النهاية في ملعب برنابيو تلك الليلة"}[lang]
    return f"{base} ({n}). " * 4


def _article(lang):
    return {"title": GOOD.get(lang, {"title": "Los blancos ganan al Getafe"})["title"],
            "summary": GOOD.get(lang, {"summary": "Los blancos vencieron 2-0 al Getafe en casa."})["summary"],
            "body": [_para(lang, i) for i in range(4)]}


def _write_todo(env):
    ct.WORK.mkdir(exist_ok=True)
    (ct.WORK / "write").mkdir(exist_ok=True)
    ct.save(ct.WORK / "write_todo.json", {"items": [{
        "id": "a1", "src_lang": "es", "title": "El Real Madrid gana al Getafe",
        "summary": "El Real Madrid venció 2-0 al Getafe en el Bernabéu.", "article": ARTICLE_ES}]})


def test_article_redige_remplace_le_chapo_et_survit_au_rafraichissement(env):
    _write_todo(env)
    ct.save(ct.WORK / "write" / "a1.json", {"id": "a1", "i18n": {l: _article(l) for l in ct.LANGS}})
    ct.cmd_ingest_write()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    for l in ct.LANGS:
        assert publishable(it, l) and len(it["i18n"][l]["body"]) == 4, l
        assert it["i18n"][l]["format"] == "deep"
    ct.save(ct.NEWS, {"items": [_item()]})          # news-sync reconstruit le fil
    ct.cmd_merge()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    assert it["i18n"]["es"]["body"] and it["i18n"]["fr"]["body"]
    ct.cmd_merge()                                  # idempotent
    assert json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]["i18n"]["es"]["body"]


def test_article_copie_ou_trop_court_rejete(env):
    _write_todo(env)
    copie = _article("es"); copie["body"] = [ARTICLE_ES[:600], ARTICLE_ES[600:1200], ARTICLE_ES[1200:1800]]
    court = _article("fr"); court["body"] = ["Le Real a gagné.", "Deux buts.", "Fin."]
    ct.save(ct.WORK / "write" / "a1.json", {"id": "a1", "i18n": {"es": copie, "fr": court, "en": _article("en")}})
    ct.cmd_ingest_write()
    it = json.loads(ct.NEWS.read_text(encoding="utf-8"))["items"][0]
    assert not it["i18n"]["es"].get("body")         # copie du source : refusée
    assert not publishable(it, "fr")                # trop court : refusé
    assert it["i18n"]["en"]["body"]


def test_prepare_write_ignore_les_articles_deja_rediges(env, monkeypatch):
    import lib.article_fetch as af
    monkeypatch.setattr(af, "article_text", lambda url, fb="": (ARTICLE_ES, "full"))
    feed = {"items": [dict(_item("a1"), url="https://x.test/1", score=5),
                      dict(_item("a2"), url="https://x.test/2", score=9),
                      dict(_item("redac-x"), url="https://x.test/3", score=99)]}
    feed["items"][0]["i18n"]["es"]["body"] = ["§1", "§2", "§3"]
    ct.save(ct.NEWS, feed)
    ct.cmd_prepare_write(4)
    todo = json.loads((ct.WORK / "write_todo.json").read_text(encoding="utf-8"))["items"]
    assert [t["id"] for t in todo] == ["a2"] and todo[0]["article"] == ARTICLE_ES
