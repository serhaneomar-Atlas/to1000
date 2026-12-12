import { test } from "node:test";
import assert from "node:assert/strict";
import { decide, parseStatsDate } from "../src/index.js";

const ms = (iso) => Date.parse(iso);

// stats.json tel qu'il était PENDANT le match du 2026-12-12, après que le
// watcher de 16:40 eut déjà fait avancer next_match vers la rencontre
// suivante. C'est l'état exact qui a rendu le but invisible.
const statsPendantMatch = {
  goals: 988,
  next_match: { kickoff_utc: "2026-12-16T17:30Z" },
  last_match: { date_iso: "2026-12-08T16:00Z" },
};

const statsAvantMatch = {
  goals: 988,
  next_match: { kickoff_utc: "2026-12-12T16:00Z" },
  last_match: { date_iso: "2026-12-08T16:00Z" },
};

test("parseStatsDate lit le format sans secondes de stats.json", () => {
  assert.equal(parseStatsDate("2026-12-16T17:30Z"), ms("2026-12-16T17:30:00Z"));
  assert.equal(parseStatsDate(""), null);
  assert.equal(parseStatsDate(undefined), null);
});

test("arme au coup d'envoi et reste en alerte 4 h", () => {
  const d = decide(statsAvantMatch, ms("2026-12-12T16:05:00Z"), 0);
  assert.equal(d.dispatch, true);
  assert.equal(d.watchUntil, ms("2026-12-12T20:00:00Z"));
});

test("declenche juste avant le coup d'envoi", () => {
  const d = decide(statsAvantMatch, ms("2026-12-12T15:57:00Z"), 0);
  assert.equal(d.dispatch, true);
});

test("REGRESSION 2026-12-12 : le but de la 58' est rattrape meme apres que next_match a avance", () => {
  // 16:05 : on arme.
  const arme = decide(statsAvantMatch, ms("2026-12-12T16:05:00Z"), 0);
  // 17:00 : but de Ronaldo. stats.json ne designe plus le match en cours.
  const auBut = decide(statsPendantMatch, ms("2026-12-12T17:00:00Z"), arme.watchUntil);
  assert.equal(auBut.dispatch, true, "doit encore declencher au moment du but");
});

test("sans etat memorise, le piege se reproduit (justifie le KV)", () => {
  const sansKv = decide(statsPendantMatch, ms("2026-12-12T17:00:00Z"), 0);
  assert.equal(sansKv.dispatch, false);
});

test("hors match : aucun declenchement", () => {
  const d = decide(statsPendantMatch, ms("2026-12-14T09:00:00Z"), 0);
  assert.equal(d.dispatch, false);
  assert.equal(d.watchUntil, 0);
});

test("l'alerte expire apres la fenetre", () => {
  const d = decide(statsPendantMatch, ms("2026-12-12T20:01:00Z"), ms("2026-12-12T20:00:00Z"));
  assert.equal(d.dispatch, false);
});

test("stats.json incomplet ne fait pas planter", () => {
  assert.equal(decide({}, Date.now(), 0).dispatch, false);
  assert.equal(decide({ next_match: {} }, Date.now(), 0).dispatch, false);
});
