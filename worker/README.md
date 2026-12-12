# to1000 — match watcher (Cloudflare Worker)

Declencheur de rattrapage du compteur de buts.

## Le probleme

`update-cr7-goals.yml` demande un run toutes les 5 min pendant les fenetres de
match. GitHub ne l'honore pas. Mesure du **2026-12-12**, fenetre 16:00 → 19:38 UTC :

| | runs |
|---|---|
| attendus (cron toutes les 5 min) | ~44 |
| reellement executes | **1** |

Consequence ce jour-la : Ronaldo marque a la **58'** (Al Nassr 2-1 Al Shabab,
coup d'envoi 16:00 UTC). Le dernier run datait de 16:37, le suivant n'est jamais
venu. Le site est reste a 988 buts pendant ~3 h.

Les crons Cloudflare, eux, sont honores. Ce Worker les utilise pour declencher
le workflow GitHub en `workflow_dispatch` — un evenement qui, lui, n'est
jamais saute.

Le Worker **ne compte rien** : toute la logique de comptage et le ledger
anti-doublon restent dans `scripts/update_stats_v2.py`. Il ne fait qu'appuyer
sur le bouton.

## Le piege qu'il couvre

Le 12/12 a 16:40, le watcher a fait avancer `next_match` vers la rencontre
suivante **alors que le match etait encore en cours**, pendant que `last_match`
pointait toujours sur le 8/12. A 17:00, au moment du but, aucun champ de
`stats.json` ne designait le match live.

Le Worker memorise donc une echeance (`watch_until`) des qu'il repere un coup
d'envoi, et continue de declencher jusqu'a 4 h apres celui-ci, meme si
`stats.json` est passe a autre chose. C'est le role du namespace KV.
`worker/test/decide.test.mjs` rejoue ce scenario exact.

## Mise en place (~10 min)

### 1. Token GitHub

github.com → Settings → Developer settings → **Fine-grained tokens** →
Generate new token :

- **Repository access** : uniquement `serhaneomar-Atlas/to1000`
- **Permissions** → Repository permissions → **Actions : Read and write**
  (c'est la seule permission necessaire)
- Expiration : au choix — note la date, le Worker s'arretera silencieusement
  le jour ou le token expire.

### 2. Namespace KV

```bash
cd worker
npx wrangler kv namespace create WATCH
```

Colle l'`id` renvoye dans `wrangler.toml` (ligne `REMPLACER_PAR_...`).

### 3. Secret + deploiement

```bash
npx wrangler secret put GH_TOKEN   # colle le token, il n'apparait jamais en clair
npx wrangler deploy
```

### 4. Verifier

Le Worker expose une sonde **en lecture seule** (elle ne declenche rien) :

```bash
curl https://to1000-match-watcher.<ton-sous-domaine>.workers.dev/
```

```json
{ "goals": 989, "next_match": "2026-12-16T17:30Z",
  "kv": "actif", "decision": "ne declencherait pas",
  "reason": "aucun match en cours" }
```

Le jour du match, `decision` passe a `declencherait`. Pour suivre en direct :

```bash
npx wrangler tail
```

## Tests

```bash
cd worker && npm test
```

## Couts

Plan gratuit Cloudflare : 100 000 requetes/jour. Le Worker en consomme 288
(une toutes les 5 min), dont une poignee seulement font un appel a GitHub.
Cote GitHub, depot public = minutes Actions gratuites.

## Si ca cesse de marcher

| Symptome | Cause probable |
|---|---|
| `wrangler tail` muet | crons non deployes — relance `wrangler deploy` |
| `dispatch HTTP 401` | token expire ou revoque |
| `dispatch HTTP 403` | permission *Actions: Read and write* manquante |
| `dispatch HTTP 404` | mauvais owner/repo, ou nom de workflow change |
| `stats.json illisible` | site injoignable ; le tick suivant reessaie |
| `kv: absent (mode degrade)` | binding KV non configure — etape 2 |
