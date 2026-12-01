// Notes de lecteurs et forum (vraie version). Tout passe par ici : le navigateur n'accède jamais directement aux tables.
// GET  ?cible=<id mesure | fil:<uuid>>  → notes publiées (+ les miennes en attente et mes votes si connecté) ; pour un fil, le fil lui-même
// GET  ?forum=1                        → discussions publiées + mesures commentées
// GET  ?moi=1          (connecté)      → mes notifications, mes messages (tous statuts), ce que je suis
// POST {action:"note", cible, anchor, type, side, texte, url, parent}   (connecté) → part en relecture
// POST {action:"fil", titre, texte, url, liens}                          (connecté) → part en relecture
// POST {action:"vote", id, valeur}  ·  {action:"signaler", id, motif}  ·  {action:"suivre", cible, on}  ·  {action:"lu"}
// La note de qualité (IA) est calculée à l'envoi et ne sert qu'à la modération : elle n'est jamais renvoyée au lecteur.
import { rpc, select, insert, del, patch, userFromToken } from "../lib/supa.js";
import { consume } from "../lib/quota.js";
import { base } from "../lib/data.js";
import * as llm from "../lib/llm.js";
import { randomUUID } from "node:crypto";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const VOLETS = { vc: "Concrètement", vp: "Pourquoi", vk: "Critiques" };
const TYPES = new Set(["source", "analyse", "avis", "question"]);
const pseudoOf = (u) => String(u?.email || "").split("@")[0] || "lecteur";
const tokenOf = (req) => String(req.headers.authorization || "").replace(/^Bearer\s+/i, "");
const enc = encodeURIComponent;
const PUB = "id,created_at,publie_le,pseudo,cible,anchor,parent,type,side,texte,url,votes";

/* le texte du point de la carte (pour l'évaluation et pour l'admin) */
export function pointText(mesureId, anchor) {
  const B = base(), f = B.fiches[mesureId]; if (!f || !anchor) return "";
  const m = /^(c|k)(\d+)$/.exec(anchor);
  if (anchor === "pq") { const lg = f.logique; return typeof lg === "string" ? lg : lg?.texte || ""; }
  if (m && m[1] === "c") return (f.concret || [])[+m[2]] || "";
  if (m && m[1] === "k") { const k = (f.critiques || [])[+m[2]]; return k ? `${k.camp || k.qui || ""} : ${k.texte || ""}` : ""; }
  return "";
}

/* évaluation interne : un modérateur IA donne une note sur 100 et un avis court. Ne juge jamais l'opinion. */
const EVAL = {
  type: "object", additionalProperties: false,
  required: ["sources", "profondeur", "ton", "pertinence", "alertes", "avis"],
  properties: {
    sources: { type: "integer", description: "0 à 30 : le message s'appuie-t-il sur une source vérifiable ? Un lien qui correspond à ce qui est cité vaut le maximum. Une source n'est pas obligatoire : un raisonnement clair sans lien peut avoir 10-15." },
    profondeur: { type: "integer", description: "0 à 30 : explique-t-il un mécanisme, des ordres de grandeur, qui est concerné ?" },
    ton: { type: "integer", description: "0 à 20 : respectueux, sans insulte ni attaque contre une personne, sans majuscules qui crient." },
    pertinence: { type: "integer", description: "0 à 20 : parle-t-il du point de la carte ou de la discussion ? Un avis assumé et argumenté est pertinent ; un « votez X » ou un slogan ne l'est pas." },
    alertes: { type: "array", items: { type: "string", enum: ["insulte", "haine", "donnees_personnelles", "consigne_de_vote", "spam", "hors_sujet", "fausse_information_probable", "source_douteuse", "lien_ne_correspond_pas"] } },
    avis: { type: "string", description: "1 ou 2 phrases pour le modérateur : ce qui va, ce qui pose problème, ce qu'il faut vérifier." }
  }
};
const SYSTEM = `Tu aides l'équipe de modération de Swipe 2027, une app neutre qui présente les programmes des candidats à la présidentielle française de 2027.
Des lecteurs ajoutent des notes (source, analyse, avis, question) sur les points d'une fiche, ou des messages dans des discussions.
Tu notes la QUALITÉ du message, jamais l'opinion : un argument pour et un argument contre, de qualité égale, doivent avoir exactement la même note, quel que soit le candidat ou le camp.
Un avis personnel est accepté s'il est présenté comme tel et argumenté. Tu signales les problèmes (alertes). Tu ne réécris pas le message. Réponds en français.`;
async function evaluer({ texte, url, type, side, contexte }) {
  try {
    const r = await Promise.race([
      llm.json({ spec: process.env.LLM_MODERATION || process.env.LLM_DEFAULT || process.env.LLM_CHAT || (process.env.ANTHROPIC_MODEL ? "anthropic:" + process.env.ANTHROPIC_MODEL : ""), system: SYSTEM, maxTokens: 600, name: "evaluer_message", description: "Évaluation interne pour la modération.", schema: EVAL,
        trace: { name: "moderation", tags: ["forum"] },
        messages: [{ role: "user", content: `${contexte}\n\nType annoncé : ${type}${side ? " (" + side + ")" : ""}\nMessage du lecteur :\n"""${texte}"""\nLien fourni : ${url || "aucun"}` }] }),
      new Promise((_, no) => setTimeout(() => no(new Error("délai")), 15000))
    ]);
    const d = r.data || {}, cl = (v, m) => Math.max(0, Math.min(m, Number(v) || 0));
    const e = { sources: cl(d.sources, 30), profondeur: cl(d.profondeur, 30), ton: cl(d.ton, 20), pertinence: cl(d.pertinence, 20), alertes: (d.alertes || []).slice(0, 6), avis: String(d.avis || "").slice(0, 400) };
    return { score: e.sources + e.profondeur + e.ton + e.pertinence, eval: e };
  } catch (err) { return { score: null, eval: { erreur: String(err.message || err).slice(0, 120) } }; }
}

async function lireReglages() { return (await select("forum_reglages", "select=*&id=eq.1").catch(() => []))[0] || { seuil: 0, auto_pub: 101, masque: 3, quota_jour: 20, quota_nouveaux: 3 }; }
async function peutPublier(user) {
  if ((await select("forum_bloques", `select=user_id&user_id=eq.${user.id}`)).length) return "bloque";
  const R = await lireReglages(), n = await rpc("forum_du_jour", { p_user: user.id });
  const nouveau = Date.now() - Date.parse(user.created_at || 0) < 7 * 864e5;
  if (n >= (nouveau ? R.quota_nouveaux : R.quota_jour)) return "quota";
  return R;
}
const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return ""; } };

export default async function handler(req, res) {
  try {
    const user = await userFromToken(tokenOf(req)).catch(() => null);
    if (req.method === "GET") {
      res.setHeader("Cache-Control", "no-store");
      if (req.query?.forum) return res.status(200).json(await rpc("forum_resume", {}));
      if (req.query?.moi) { if (!user) return res.status(401).json({ error: "connexion" }); return res.status(200).json(await rpc("forum_moi", { p_user: user.id })); }
      const cible = String(req.query?.cible || "");
      const isFil = cible.startsWith("fil:");
      if (isFil ? !UUID.test(cible.slice(4)) : !base().byId[cible]) return res.status(400).json({ error: "cible" });
      const [notes, mine, fil] = await Promise.all([
        select("forum_notes", `select=${PUB}&cible=eq.${enc(cible)}&statut=eq.publie&order=created_at.asc&limit=500`),
        user ? select("forum_notes", `select=${PUB},statut&cible=eq.${enc(cible)}&user_id=eq.${user.id}&statut=in.(attente,refuse)&order=created_at.desc&limit=50`) : [],
        isFil ? select("forum_fils", `select=id,created_at,publie_le,pseudo,titre,texte,url,liens,votes,statut,user_id&id=eq.${cible.slice(4)}`) : []
      ]);
      const f = fil[0];
      if (isFil && (!f || (f.statut !== "publie" && f.user_id !== user?.id))) return res.status(404).json({ error: "inconnu" });
      const ids = [...notes.map((n) => n.id), ...(f ? [f.id] : [])];
      const votes = user && ids.length ? await select("forum_votes", `select=objet,valeur&user_id=eq.${user.id}&objet=in.(${ids.join(",")})`) : [];
      const suivi = user ? (await select("forum_suivis", `select=cible&user_id=eq.${user.id}&cible=eq.${enc(cible)}`)).length > 0 : false;
      if (f) delete f.user_id;
      return res.status(200).json({ notes, mine, votes, suivi, fil: f || null });
    }
    if (req.method !== "POST") return res.status(405).end();
    const b = req.body || {}, action = String(b.action || "");
    if (!user) return res.status(401).json({ error: "connexion" });

    if (action === "vote") {
      if (!UUID.test(String(b.id))) return res.status(400).json({ error: "id" });
      const v = await rpc("forum_vote", { p_user: user.id, p_objet: b.id, p_valeur: Number(b.valeur) === -1 ? -1 : 1 });
      return res.status(200).json({ votes: v });
    }
    if (action === "signaler") {
      if (!UUID.test(String(b.id))) return res.status(400).json({ error: "id" });
      await rpc("forum_signaler", { p_user: user.id, p_objet: b.id, p_motif: String(b.motif || "").slice(0, 60) });
      return res.status(200).json({ ok: true });
    }
    if (action === "suivre") {
      const c = String(b.cible || "");
      if (!(base().byId[c] || (c.startsWith("fil:") && UUID.test(c.slice(4))))) return res.status(400).json({ error: "cible" });
      if (b.on) await insert("forum_suivis", { user_id: user.id, cible: c }).catch(() => {}); else await del("forum_suivis", `user_id=eq.${user.id}&cible=eq.${enc(c)}`);
      return res.status(200).json({ ok: true });
    }
    if (action === "lu") {
      await patch("forum_notifs", `user_id=eq.${user.id}&lu=eq.false`, { lu: true });
      return res.status(200).json({ ok: true });
    }
    if (action !== "note" && action !== "fil") return res.status(400).json({ error: "action" });

    // publier : compte non bloqué, quota du compte et de l'adresse
    const R = await peutPublier(user); if (typeof R === "string") return res.status(R === "quota" ? 429 : 403).json({ error: R });
    const texte = String(b.texte || "").trim(), url = String(b.url || "").trim();
    if (texte.length < 2 || texte.length > (action === "fil" ? 5000 : 3000)) return res.status(400).json({ error: "texte" });
    if (url && !/^https?:\/\/\S{3,500}$/.test(url)) return res.status(400).json({ error: "url" });
    const B = base();

    if (action === "fil") {
      const titre = String(b.titre || "").trim(); if (titre.length < 8 || titre.length > 160) return res.status(400).json({ error: "titre" });
      const liens = (Array.isArray(b.liens) ? b.liens : []).filter((l) => Array.isArray(l) && ((l[0] === "P" && B.candidats[l[1]]) || (l[0] === "m" && B.byId[l[1]]) || (l[0] === "th" && /^[a-z-]{2,30}$/.test(l[1])))).slice(0, 8);
      const ctx = `Nouvelle discussion dans le forum.\nTitre : ${titre}\nLiée à : ${liens.map((l) => l[0] === "m" ? "mesure « " + B.byId[l[1]].t + " »" : l[0] === "P" ? "candidat " + B.candidats[l[1]].cand : "sujet " + l[1]).join(" ; ") || "rien"}`;
      if (!(await consume(req, "forum"))) return res.status(429).json({ error: "quota" });   // quota par adresse, compté seulement pour un envoi valide
      const E = await evaluer({ texte: titre + "\n\n" + texte, url, type: "discussion", contexte: ctx });
      const statut = E.score != null && R.seuil > 0 && E.score < R.seuil ? "refuse" : E.score != null && E.score >= R.auto_pub ? "publie" : "attente";
      const id = randomUUID();
      await insert("forum_fils", { id, user_id: user.id, pseudo: pseudoOf(user), titre, texte, url: url || null, liens, statut, score: E.score, eval: E.eval, publie_le: statut === "publie" ? new Date().toISOString() : null, motif: statut === "refuse" ? "seuil" : null });
      if (statut === "publie") await insert("forum_notifs", { user_id: user.id, type: "publie", cible: "fil:" + id, objet: id }).catch(() => {});
      return res.status(200).json({ ok: true, id });
    }

    // une note (sur un point de carte) ou un message (dans une discussion)
    const cible = String(b.cible || ""), isFil = cible.startsWith("fil:");
    const mesure = isFil ? null : B.byId[cible];
    if (!mesure && !(isFil && UUID.test(cible.slice(4)))) return res.status(400).json({ error: "cible" });
    const anchor = isFil ? "" : String(b.anchor || "");
    if (!isFil && !/^(c\d{1,2}|pq|k\d{1,2}|vc|vp|vk)?$/.test(anchor)) return res.status(400).json({ error: "point" });   // un point de la carte, ou vide = avis sur la mesure en général
    const type = TYPES.has(b.type) ? b.type : "analyse", side = type === "avis" && ["pour", "contre"].includes(b.side) ? b.side : null;
    if (type === "avis" && !side) return res.status(400).json({ error: "camp" });
    if (type === "source" && !url) return res.status(400).json({ error: "url" });
    let parent = null, parentTxt = "";
    if (b.parent) {
      if (!UUID.test(String(b.parent))) return res.status(400).json({ error: "parent" });
      const p = (await select("forum_notes", `select=id,cible,texte,statut&id=eq.${b.parent}`))[0];
      if (!p || p.cible !== cible || p.statut !== "publie") return res.status(400).json({ error: "parent" });
      parent = p.id; parentTxt = p.texte;
    }
    let ctx;
    if (isFil) { const f = (await select("forum_fils", `select=titre,statut&id=eq.${cible.slice(4)}`))[0]; if (!f || f.statut !== "publie") return res.status(400).json({ error: "cible" }); ctx = `Message dans la discussion « ${f.titre} ».`; }
    else ctx = `Mesure de ${B.candidats[mesure.P]?.cand || mesure.P} : « ${mesure.t} »\n` + (!anchor ? "Le lecteur parle de la mesure en général." : VOLETS[anchor] ? `Le lecteur parle du volet « ${VOLETS[anchor]} » de la fiche en général.` : `Point de la fiche concerné : « ${pointText(cible, anchor).slice(0, 900)} »`);
    if (parentTxt) ctx += `\nEn réponse à : « ${parentTxt.slice(0, 600)} »`;
    if (!(await consume(req, "forum"))) return res.status(429).json({ error: "quota" });   // quota par adresse, compté seulement pour un envoi valide
    const E = await evaluer({ texte, url, type, side, contexte: ctx });
    const statut = E.score != null && R.seuil > 0 && E.score < R.seuil ? "refuse" : E.score != null && E.score >= R.auto_pub ? "publie" : "attente";
    const id = randomUUID();
    await insert("forum_notes", { id, user_id: user.id, pseudo: pseudoOf(user), cible, anchor, parent, type, side, texte, url: url || null, statut, score: E.score, eval: E.eval, motif: statut === "refuse" ? "seuil" : null });
    await insert("forum_suivis", { user_id: user.id, cible }).catch(() => {});   // ce qu'on commente est suivi
    if (statut === "publie") await rpc("forum_moderer", { p_kind: "note", p_id: id, p_decision: "publier", p_motif: "auto" }).catch(() => {});
    return res.status(200).json({ ok: true, id, statut: statut === "publie" ? "publie" : "attente" });   // un refus automatique reste « en attente » côté lecteur
  } catch (e) {
    console.error("notes:", e.message);
    res.status(500).json({ error: "erreur" });
  }
}
