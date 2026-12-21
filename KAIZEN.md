# Kaizen — audit live to1000.com — 2026-12-21

> Audit automatique read-only (généré 2026-12-21 16:45 UTC). **Aucune correction appliquée** — ce rapport PROPOSE, il ne modifie pas le site. Source de vérité = le live `https://to1000.com`.

## 🔴 Priorité
- `stats.json` périmé — 4.9 jours (2026-12-16T17:57:41.257450Z). Relancer `update_stats_v2.py`.
- Pages clés en erreur: /blog/ → 404

## 🟠 À surveiller
- Schema FAQPage présent — Google a retiré les rich results FAQ (mai 2026); inerte, retirable.

## 🟢 Sain
- `news.json` frais — généré il y a 1.7h (2026-12-21T15:03:41.107008Z).
- Compteur cohérent partout: 991.
- Sitemap: 17854 URLs.

## 💡 Quick wins
_—_

## 📊 Métriques
- **news_generated_at**: 2026-12-21T15:03:41.107008Z
- **news_items**: 50
- **news_with_image**: 44
- **news_feeds_failed**: None
- **stats_goals**: 991
- **stats_remaining**: 9
- **stats_last_updated**: 2026-12-16T17:57:41.257450Z
- **next_match**: Al Nassr vs Al Wasl (2026-12-27T16:00Z)
- **home_goals_seen**: ['991']
- **goals_page_title**: All 991 Goals
- **sitemap_urls**: 17854
- **hreflang**: 2
- **jsonld_blocks**: 7
- **img_lazy**: 0/1

---
_Prochain audit automatique: lundi suivant. Lancer à la demande: `python scripts/kaizen_audit.py`._