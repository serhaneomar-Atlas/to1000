# Kaizen — audit live to1000.com — 2026-12-07

> Audit automatique read-only (généré 2026-12-07 20:38 UTC). **Aucune correction appliquée** — ce rapport PROPOSE, il ne modifie pas le site. Source de vérité = le live `https://to1000.com`.

## 🔴 Priorité
- `stats.json` périmé — 3.0 jours (2026-12-04T19:29:00.289943Z). Relancer `update_stats_v2.py`.
- Pages clés en erreur: /blog/ → 404

## 🟠 À surveiller
- Schema FAQPage présent — Google a retiré les rich results FAQ (mai 2026); inerte, retirable.

## 🟢 Sain
- `news.json` frais — généré il y a 9.1h (2026-12-07T11:32:55.449837Z).
- Compteur cohérent partout: 988.
- Sitemap: 17853 URLs.

## 💡 Quick wins
_—_

## 📊 Métriques
- **news_generated_at**: 2026-12-07T11:32:55.449837Z
- **news_items**: 46
- **news_with_image**: 40
- **news_feeds_failed**: None
- **stats_goals**: 988
- **stats_remaining**: 12
- **stats_last_updated**: 2026-12-04T19:29:00.289943Z
- **next_match**: Al-Gharafa vs Al Nassr (2026-12-08T16:00Z)
- **home_goals_seen**: ['988']
- **goals_page_title**: All 988 Goals
- **sitemap_urls**: 17853
- **hreflang**: 2
- **jsonld_blocks**: 7
- **img_lazy**: 0/1

---
_Prochain audit automatique: lundi suivant. Lancer à la demande: `python scripts/kaizen_audit.py`._