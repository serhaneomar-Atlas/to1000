/**
 * to1000 — déclencheur de rattrapage du compteur de buts.
 *
 * POURQUOI CE WORKER EXISTE
 * GitHub Actions n'honore pas les crons rapprochés. Mesure du 2026-12-12 sur
 * update-cr7-goals.yml (cron toutes les 5 min, 16-23 UTC) : 1 run réel entre 16:00 et
 * 19:38 UTC au lieu de ~44, soit ~98 % de runs sautés. Résultat concret : le
 * but de Ronaldo à la 58' (Al Nassr 2-1 Al Shabab) est resté invisible sur le
 * site pendant près de 3 h. Les crons Cloudflare, eux, sont honorés.
 *
 * Ce Worker ne calcule rien : il se contente de déclencher le workflow GitHub
 * existant (workflow_dispatch, jamais sauté), qui garde toute la logique de
 * comptage et son ledger anti-doublon.
 *
 * LE PIÈGE QU'IL FAUT COUVRIR
 * Pendant le match du 2026-12-12, le watcher a fait avancer `next_match` vers
 * la rencontre suivante DÈS 16:40, alors que `last_match` pointait encore sur
 * le 8/12. À 17:00, au moment du but, aucun des deux champs de stats.json ne
 * désignait le match en cours. Une fenêtre déduite uniquement de stats.json
 * se serait donc refermée juste avant le but.
 * D'où `watch_until` : dès qu'un coup d'envoi est repéré, on mémorise une
 * échéance et on continue de déclencher jusque-là, même si stats.json est
 * passé à autre chose entre-temps.
 */

const PRE_KICKOFF_MS = 5 * 60 * 1000;    // on arme juste avant le coup d'envoi
const MATCH_WINDOW_MS = 4 * 60 * 60 * 1000; // 90' + mi-temps + arrêts + marge
const DAILY_SAFETY_HOUR = 3;  // UTC : un filet quotidien si tout le reste rate

/** stats.json écrit "2026-12-16T17:30Z" : sans minutes de décalage, Date ne
 *  le parse pas partout de la même façon. On normalise en "...:00Z". */
export function parseStatsDate(value) {
  if (typeof value !== "string" || !value) return null;
  const normalised = /\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$/.test(value)
    ? value.replace(/Z$/, ":00Z")
    : value;
  const ms = Date.parse(normalised);
  return Number.isNaN(ms) ? null : ms;
}

/**
 * Décide s'il faut déclencher, et jusqu'à quand rester en alerte.
 * Pure : testable sans réseau (voir worker/test/decide.test.mjs).
 */
export function decide(stats, nowMs, watchUntilMs) {
  const kickoffs = [
    stats?.next_match?.kickoff_utc,
    stats?.last_match?.date_iso,
  ].map(parseStatsDate).filter((ms) => ms !== null);

  let watchUntil = watchUntilMs || 0;
  for (const kickoff of kickoffs) {
    // Un coup d'envoi "actif" : déjà commencé (ou imminent) et pas trop vieux.
    if (nowMs >= kickoff - PRE_KICKOFF_MS && nowMs < kickoff + MATCH_WINDOW_MS) {
      watchUntil = Math.max(watchUntil, kickoff + MATCH_WINDOW_MS);
    }
  }

  if (nowMs < watchUntil) {
    return { dispatch: true, watchUntil, reason: "fenetre de match" };
  }
  return { dispatch: false, watchUntil: 0, reason: "aucun match en cours" };
}

async function readStats(env) {
  const url = env.STATS_URL || "https://to1000.com/stats.json";
  // cache:no-store — sinon le Worker relit la version mise en cache par
  // Cloudflare et ne voit jamais le coup d'envoi arriver.
  const res = await fetch(url, {
    cf: { cacheTtl: 0, cacheEverything: false },
    headers: { "cache-control": "no-cache" },
  });
  if (!res.ok) throw new Error(`stats.json HTTP ${res.status}`);
  return res.json();
}

async function dispatchWorkflow(env) {
  const owner = env.GH_OWNER;
  const repo = env.GH_REPO;
  const workflow = env.GH_WORKFLOW || "update-cr7-goals.yml";
  if (!env.GH_TOKEN) throw new Error("secret GH_TOKEN absent");

  const res = await fetch(
    `https://api.github.com/repos/${owner}/${repo}/actions/workflows/${workflow}/dispatches`,
    {
      method: "POST",
      headers: {
        authorization: `Bearer ${env.GH_TOKEN}`,
        accept: "application/vnd.github+json",
        "x-github-api-version": "2022-11-28",
        // GitHub exige un User-Agent ; volontairement générique.
        "user-agent": "to1000-match-watcher",
        "content-type": "application/json",
      },
      body: JSON.stringify({ ref: env.GH_REF || "main" }),
    },
  );
  // 204 = accepté. Tout le reste mérite un log lisible dans `wrangler tail`.
  if (res.status !== 204) {
    throw new Error(`dispatch HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`);
  }
}

async function tick(env, now) {
  const nowMs = now.getTime();

  // Filet quotidien : même si aucun match n'est détecté, on resynchronise une
  // fois par jour (le cron nocturne de GitHub est sauté lui aussi).
  if (now.getUTCHours() === DAILY_SAFETY_HOUR && now.getUTCMinutes() < 5) {
    await dispatchWorkflow(env);
    console.log("dispatch: filet quotidien");
    return;
  }

  let stats;
  try {
    stats = await readStats(env);
  } catch (err) {
    // Site injoignable : on ne déclenche rien, le tick suivant réessaiera.
    console.log(`stats.json illisible: ${err.message}`);
    return;
  }

  // KV optionnel : sans binding, on retombe sur une fenêtre purement déduite
  // de stats.json (fonctionne, mais ne couvre pas le piège décrit en tête).
  const stored = env.WATCH ? await env.WATCH.get("watch_until") : null;
  const { dispatch, watchUntil, reason } = decide(stats, nowMs, Number(stored) || 0);

  if (env.WATCH) {
    if (watchUntil) {
      // expirationTtl borne l'écriture : la clé disparaît d'elle-même.
      const ttl = Math.max(60, Math.ceil((watchUntil - nowMs) / 1000));
      await env.WATCH.put("watch_until", String(watchUntil), { expirationTtl: ttl });
    } else if (stored) {
      await env.WATCH.delete("watch_until");
    }
  }

  if (!dispatch) {
    console.log(`pas de dispatch: ${reason}`);
    return;
  }
  await dispatchWorkflow(env);
  console.log(`dispatch: ${reason}, en alerte jusqu'a ${new Date(watchUntil).toISOString()}`);
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(tick(env, new Date(event.scheduledTime)));
  },

  // Sonde manuelle : `curl https://<worker>.workers.dev/` affiche la décision
  // SANS déclencher quoi que ce soit. Pratique pour vérifier la config.
  async fetch(request, env) {
    const nowMs = Date.now();
    try {
      const stats = await readStats(env);
      const stored = env.WATCH ? await env.WATCH.get("watch_until") : null;
      const d = decide(stats, nowMs, Number(stored) || 0);
      return Response.json({
        now: new Date(nowMs).toISOString(),
        goals: stats.goals,
        next_match: stats?.next_match?.kickoff_utc ?? null,
        last_match: stats?.last_match?.date_iso ?? null,
        kv: env.WATCH ? "actif" : "absent (mode degrade)",
        decision: d.dispatch ? "declencherait" : "ne declencherait pas",
        reason: d.reason,
      });
    } catch (err) {
      return Response.json({ error: err.message }, { status: 500 });
    }
  },
};
