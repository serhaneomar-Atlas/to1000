"""
claude_translate.py — traduction des actus par Claude (abonnement Max), en
remplacement de Gemini quand son crédit est épuisé (panne du 23/10/2026).

Trois commandes, aucune n'appelle d'API elle-même (c'est le workflow
news-translate.yml qui fait travailler Claude entre `prepare` et `ingest`) :

  prepare  → .translate/todo.json : les articles du fil auxquels il manque une
             version publiable en fr / en / es / ar, avec le texte source, la
             liste des langues manquantes et le glossaire des noms propres.
  ingest   → lit .translate/done.json (écrit par Claude), valide chaque
             traduction, la range dans EDITORIAL/state/claude_translations.json
             (le « magasin »), puis applique le magasin au fil.
  merge    → applique le magasin au fil sans rien demander à Claude. news-sync
             l'appelle après chaque rafraîchissement : sinon le fil reconstruit
             toutes les heures effacerait les traductions.

  prepare-write → .translate/write_todo.json : les meilleurs articles du fil
             (score), avec le TEXTE COMPLET de l'article source récupéré.
  ingest-write  → lit .translate/write/<id>.json (un article rédigé par Claude
             dans les 4 langues : titre, chapô, 4 à 7 paragraphes), le valide
             (longueur, langue, pas de copie du source) et le range au magasin.

Pourquoi la rédaction (16/12/2026) : sans Gemini, le fil n'affichait que le
chapô RSS de la source, c'est-à-dire sa première phrase. Omar : « ce n'est même
pas un résumé ». Les meilleurs articles sont maintenant réécrits en entier.

Les traductions entrent avec engine="redaction" : moteur déjà accepté par le
contrat de langue (news_locale.py et locale-news.js).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from news_locale import publishable  # noqa: E402

try:
    from lib.glossary import prompt_block, protected_terms, repair_pack
except ImportError:  # dégradation douce
    def prompt_block(_t, _l=None): return ""
    def protected_terms(*_t, **_k): return []
    def repair_pack(p): return p

NEWS = ROOT / "public" / "news.json"
STORE = ROOT / "EDITORIAL" / "state" / "claude_translations.json"
WORK = ROOT / ".translate"
LANGS = ("fr", "en", "es", "ar")
ENGINE = "redaction"
STORE_MAX = 800
_AR = re.compile(r"[؀-ۿ]")


def gh(level: str, msg: str) -> None:
    print(f"::{level}::{msg}", flush=True)


def load(p: Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def save(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)  # écriture atomique : un run tué ne laisse pas un JSON coupé


def src_lang(it: dict) -> str:
    return str((it.get("primary_source") or {}).get("lang") or it.get("source_lang") or "").lower()[:2]


def source_text(it: dict) -> tuple[str, str]:
    """(titre, résumé) dans la langue d'origine."""
    e = (it.get("i18n") or {}).get(src_lang(it)) or {}
    return (e.get("title") or it.get("title") or "").strip(), (e.get("summary") or it.get("summary") or "").strip()


def fingerprint(it: dict) -> str:
    t, s = source_text(it)
    e = (it.get("i18n") or {}).get(src_lang(it)) or {}
    if e.get("by") == "claude":  # version source déjà réécrite : on revient au texte d'origine
        t, s = (it.get("title") or "").strip(), (it.get("summary") or "").strip()
    return hashlib.sha1(f"{src_lang(it)}|{t}|{s}".encode("utf-8")).hexdigest()[:12]


def missing_langs(it: dict) -> list[str]:
    if (it.get("editorial") or {}).get("publish") is False:
        return []
    return [l for l in LANGS if not publishable(it, l)]


# ── prepare ────────────────────────────────────────────────────────────────
def cmd_prepare(limit: int) -> int:
    feed = load(NEWS, {})
    store = load(STORE, {})
    todo = []
    for it in feed.get("items", []):
        rec = store.get(it.get("id") or "") or {}
        if rec.get("skip") and rec.get("fp") == fingerprint(it):
            continue  # déjà écarté par Claude (direct, paris…) : on ne redemande pas
        miss = missing_langs(it)
        title, summary = source_text(it)
        if not miss or not title or not summary:
            continue
        terms = protected_terms(title, summary)
        todo.append({
            "id": it.get("id"),
            "src_lang": src_lang(it) or "inconnue",
            "title": title,
            "summary": summary[:1500],
            "source": (it.get("primary_source") or {}).get("name") or "",
            "missing": miss,
            "noms_propres": terms,
            "consignes_noms": prompt_block(terms, miss),
        })
        if len(todo) >= limit:
            break
    WORK.mkdir(exist_ok=True)
    save(WORK / "todo.json", {"generated_at": datetime.now(timezone.utc).isoformat(), "items": todo})
    total = sum(len(t["missing"]) for t in todo)
    print(f"[translate] {len(todo)} articles à traiter, {total} traductions manquantes")
    import os
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"count={len(todo)}\n")
    return 0


# ── validation ─────────────────────────────────────────────────────────────
def valid_entry(lang: str, e: dict, src_title: str, src_summary: str) -> str | None:
    """None si correct, sinon la raison du rejet."""
    if not isinstance(e, dict):
        return "format"
    t, s = (e.get("title") or "").strip(), (e.get("summary") or "").strip()
    if not (5 <= len(t) <= 220):
        return "titre-longueur"
    if not (15 <= len(s) <= 1500):
        return "résumé-longueur"
    if t == src_title or s == src_summary:
        return "identique-au-source"
    if lang == "ar":
        if not (_AR.search(t) and _AR.search(s)):
            return "arabe-absent"
    elif _AR.search(t + s):
        return "arabe-dans-latin"
    return None


def apply_store(feed: dict, store: dict) -> int:
    """Pose les traductions du magasin sur le fil. Renvoie le nombre posé."""
    n = 0
    for it in feed.get("items", []):
        rec = store.get(it.get("id") or "")
        if not rec or rec.get("fp") != fingerprint(it):
            continue  # article modifié depuis : la traduction ne correspond plus
        if rec.get("skip"):
            # Même effet que le rejet du rédacteur en chef Gemini : l'article
            # utilitaire (direct, paris, « comment regarder ») n'est pas publié.
            if (it.get("editorial") or {}).get("publish") is not False:
                it["editorial"] = {"publish": False, "reason": rec["skip"], "by": "claude"}
                n += 1  # compte comme modification : le fil doit être réécrit
            continue
        i18n = it.setdefault("i18n", {})
        for lang, e in (rec.get("i18n") or {}).items():
            old = i18n.get(lang)
            if is_written(e):
                # Un article rédigé remplace le chapô RSS, même publiable,
                # mais jamais un autre article déjà rédigé (Rédaction, Gemini).
                if is_written(old) and publishable(it, lang):
                    continue
            elif publishable(it, lang):
                continue  # une version publiable existe déjà (source ou Gemini)
            i18n[lang] = dict(e)
            if publishable(it, lang):
                n += 1
            elif old is None:  # ne jamais laisser une entrée non affichable
                i18n.pop(lang, None)
            else:
                i18n[lang] = old
    return n


def is_written(e) -> bool:
    """Vrai si l'entrée porte un article rédigé (corps de plusieurs paragraphes)."""
    return isinstance(e, dict) and len([p for p in (e.get("body") or []) if str(p).strip()]) >= 2


def cmd_merge() -> int:
    feed, store = load(NEWS, {}), load(STORE, {})
    if not store or not feed:
        print("[translate] magasin vide ou fil absent — rien à appliquer")
        return 0
    n = apply_store(feed, store)
    if n:
        save(NEWS, feed)
    print(f"[translate] {n} traductions du magasin appliquées au fil")
    return 0


# ── ingest ─────────────────────────────────────────────────────────────────
def cmd_ingest() -> int:
    done = load(WORK / "done.json", None)
    todo = {t["id"]: t for t in load(WORK / "todo.json", {}).get("items", [])}
    feed, store = load(NEWS, {}), load(STORE, {})
    by_id = {it.get("id"): it for it in feed.get("items", [])}
    if not isinstance(done, dict) or not isinstance(done.get("items"), list):
        gh("warning", "Claude n'a pas produit .translate/done.json exploitable — rien d'appliqué")
        return 0
    ok, rejected = 0, {}
    now = datetime.now(timezone.utc).isoformat()
    for row in done["items"]:
        iid = row.get("id") if isinstance(row, dict) else None
        t, it = todo.get(iid), by_id.get(iid)
        if not t or not it:
            continue
        reason = str(row.get("skip") or "").strip()
        if reason:
            store[iid] = {"fp": fingerprint(it), "skip": reason[:120], "at": now}
            rejected["écarté-non-article"] = rejected.get("écarté-non-article", 0) + 1
            continue
        pack = {}
        for lang in t["missing"]:
            e = (row.get("i18n") or {}).get(lang)
            why = valid_entry(lang, e, t["title"], t["summary"])
            if why:
                rejected[why] = rejected.get(why, 0) + 1
                continue
            pack[lang] = {"title": e["title"].strip(), "summary": e["summary"].strip(),
                          "body": [], "format": "brief", "engine": ENGINE, "by": "claude"}
        if not pack:
            continue
        pack = repair_pack(pack)
        for e in pack.values():  # repair_pack ne touche que title/summary
            e.setdefault("engine", ENGINE)
        rec = store.get(iid) or {}
        if rec.get("fp") != fingerprint(it):
            rec = {"fp": fingerprint(it), "i18n": {}}
        rec["i18n"].update(pack)
        rec["at"] = now
        store[iid] = rec
        ok += len(pack)
    # magasin borné : on garde les plus récents
    if len(store) > STORE_MAX:
        for k in sorted(store, key=lambda k: store[k].get("at", ""))[:-STORE_MAX]:
            store.pop(k, None)
    save(STORE, store)
    applied = apply_store(feed, store)
    if applied:
        save(NEWS, feed)
    msg = f"{ok} traductions validées, {applied} appliquées au fil"
    if rejected:
        msg += " · rejets : " + ", ".join(f"{k}={v}" for k, v in sorted(rejected.items()))
    gh("notice", "[translate] " + msg)
    return 0


# ── rédaction complète ─────────────────────────────────────────────────────
WRITE_MIN_SOURCE = 900      # en dessous, on n'a qu'une amorce : pas d'article honnête possible
WORDS_MIN = {"fr": 170, "en": 160, "es": 170, "ar": 120}
_WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.U)


def _words(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text or "")]


def copied_spans(text: str, source: str, n: int = 9) -> int:
    """Nombre de suites de n mots reprises telles quelles du source."""
    src = _words(source)
    grams = {tuple(src[i:i + n]) for i in range(max(0, len(src) - n + 1))}
    w = _words(text)
    return sum(1 for i in range(max(0, len(w) - n + 1)) if tuple(w[i:i + n]) in grams)


def valid_article(lang: str, e: dict, t: dict) -> str | None:
    why = valid_entry(lang, e, t["title"], t["summary"])
    if why:
        return why
    body = e.get("body")
    if not isinstance(body, list) or not all(isinstance(p, str) for p in body):
        return "corps-format"
    body = [p.strip() for p in body if p.strip()]
    if not 3 <= len(body) <= 9:
        return "corps-paragraphes"
    if any(len(p) > 1600 for p in body):
        return "paragraphe-trop-long"
    text = " ".join(body)
    if len(_words(text)) < WORDS_MIN.get(lang, 160):
        return "article-trop-court"
    if lang == "ar":
        if len(_AR.findall(text)) < len(text) * 0.5:
            return "arabe-absent"
    elif _AR.search(text):
        return "arabe-dans-latin"
    if lang == t.get("src_lang") and copied_spans(text + " " + e.get("summary", ""), t.get("article", "")) > 6:
        return "copie-du-source"
    return None


def cmd_prepare_write(limit: int) -> int:
    try:
        from lib.article_fetch import article_text
    except ImportError:
        gh("warning", "article_fetch indisponible — pas de rédaction ce run")
        article_text = None
    try:
        from editorial import is_non_editorial
    except Exception:  # noqa: BLE001
        def is_non_editorial(_t): return False
    feed, store = load(NEWS, {}), load(STORE, {})
    now = datetime.now(timezone.utc).isoformat()
    todo, fetched = [], 0
    items = sorted(feed.get("items", []), key=lambda i: (-(i.get("score") or 0), i.get("published_at") or ""))
    for it in items if article_text else []:
        iid = it.get("id") or ""
        if len(todo) >= limit or fetched >= limit * 4:
            break
        if iid.startswith("redac-") or (it.get("editorial") or {}).get("publish") is False:
            continue
        if any(is_written(e) for e in (it.get("i18n") or {}).values()):
            continue
        rec = store.get(iid) or {}
        fp = fingerprint(it)
        if rec.get("fp") == fp and (rec.get("skip") or rec.get("written") or rec.get("no_source")):
            continue
        title = (it.get("title") or "").strip()
        summary = (it.get("summary") or "").strip()
        url = it.get("url") or ""
        if not title or not url.startswith("http") or is_non_editorial(title):
            continue
        fetched += 1
        text, origin = article_text(url, summary)
        if origin != "full" or len(text) < WRITE_MIN_SOURCE:
            # source illisible (JS, paywall) : noté pour ne pas la retenter à chaque run
            rec = rec if rec.get("fp") == fp else {"fp": fp, "i18n": {}}
            rec["no_source"], rec["at"] = True, now
            store[iid] = rec
            continue
        terms = protected_terms(title, text[:3000])
        todo.append({
            "id": iid,
            "src_lang": src_lang(it) or "inconnue",
            "source": (it.get("primary_source") or {}).get("name") or "",
            "url": url,
            "title": title,
            "summary": summary[:1500],
            "article": text,
            "noms_propres": terms,
            "consignes_noms": prompt_block(terms, list(LANGS)),
        })
    save(STORE, store)
    WORK.mkdir(exist_ok=True)
    (WORK / "write").mkdir(exist_ok=True)
    save(WORK / "write_todo.json", {"generated_at": now, "items": todo})
    print(f"[write] {len(todo)} articles à rédiger ({fetched} sources lues)")
    import os
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"write_count={len(todo)}\n")
    return 0


def cmd_ingest_write() -> int:
    todo = {t["id"]: t for t in load(WORK / "write_todo.json", {}).get("items", [])}
    feed, store = load(NEWS, {}), load(STORE, {})
    by_id = {it.get("id"): it for it in feed.get("items", [])}
    ok, rejected = 0, {}
    now = datetime.now(timezone.utc).isoformat()
    for iid, t in todo.items():
        row, it = load(WORK / "write" / f"{iid}.json", None), by_id.get(iid)
        if not isinstance(row, dict) or not it:
            rejected["fichier-absent"] = rejected.get("fichier-absent", 0) + 1
            continue
        rec = store.get(iid) or {}
        if rec.get("fp") != fingerprint(it):
            rec = {"fp": fingerprint(it), "i18n": {}}
        reason = str(row.get("skip") or "").strip()
        if reason:
            store[iid] = {"fp": fingerprint(it), "skip": reason[:120], "at": now}
            rejected["écarté-non-article"] = rejected.get("écarté-non-article", 0) + 1
            continue
        pack = {}
        for lang in LANGS:
            e = (row.get("i18n") or {}).get(lang)
            why = valid_article(lang, e, t) if isinstance(e, dict) else "langue-absente"
            if why:
                rejected[why] = rejected.get(why, 0) + 1
                continue
            pack[lang] = {"title": e["title"].strip(), "summary": e["summary"].strip(),
                          "body": [p.strip() for p in e["body"] if p.strip()],
                          "format": "deep", "engine": ENGINE, "by": "claude"}
        if not pack:
            continue
        pack = repair_pack(pack)
        for e in pack.values():
            e.setdefault("engine", ENGINE)
        rec.setdefault("i18n", {}).update(pack)
        rec["written"], rec["at"] = True, now
        rec.pop("no_source", None)
        store[iid] = rec
        ok += 1
    save(STORE, store)
    applied = apply_store(feed, store)
    if applied:
        save(NEWS, feed)
    msg = f"{ok} articles rédigés validés, {applied} versions appliquées au fil"
    if rejected:
        msg += " · rejets : " + ", ".join(f"{k}={v}" for k, v in sorted(rejected.items()))
    gh("notice", "[write] " + msg)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare"); p.add_argument("--limit", type=int, default=20)
    sub.add_parser("ingest")
    sub.add_parser("merge")
    w = sub.add_parser("prepare-write"); w.add_argument("--limit", type=int, default=4)
    sub.add_parser("ingest-write")
    a = ap.parse_args()
    if a.cmd == "prepare":
        return cmd_prepare(a.limit)
    if a.cmd == "ingest":
        return cmd_ingest()
    if a.cmd == "prepare-write":
        return cmd_prepare_write(a.limit)
    if a.cmd == "ingest-write":
        return cmd_ingest_write()
    return cmd_merge()


if __name__ == "__main__":
    sys.exit(main())
