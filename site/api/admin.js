// Tableau de bord privé. En-tête x-admin-key = variable d'environnement ADMIN_PASSWORD.
// GET                 → statistiques, dernières questions, fiches générées
// DELETE ?fiche=<id>  → supprime une fiche générée (elle pourra être régénérée)
import { timingSafeEqual } from "node:crypto";
import { rpc, select, del, patch } from "../lib/supa.js";
import { consume } from "../lib/quota.js";
import { base } from "../lib/data.js";

function ok(req) {
  const a = Buffer.from(String(req.headers["x-admin-key"] || "")), b = Buffer.from(String(process.env.ADMIN_PASSWORD || ""));
  return b.length >= 8 && a.length === b.length && timingSafeEqual(a, b);
}

export default async function handler(req, res) {
  // Seuls les essais ratés sont comptés (60 par jour et par IP) : l'admin connecté navigue sans limite.
  if (!ok(req)) return (await consume(req, "admin")) ? res.status(401).json({ error: "mot_de_passe" }) : res.status(429).json({ error: "quota" });
  try {
    if (req.method === "PATCH" && req.query?.reset === "quotas") {   // remet à zéro les limites du jour de tous les visiteurs (IA, fiches, profil, remarques, inscriptions)
      const jour = new Date().toISOString().slice(0, 10);
      await patch("usage", `jour=eq.${jour}&kind=in.(chat,fiche,profil,remarque,inscription)`, { n: 0 });
      return res.status(200).json({ ok: true, jour });
    }
    if (req.query?.forum) {                           // ---------- modération du forum (notes de lecteurs + discussions) ----------
      const k = String(req.query.forum), U = /^[0-9a-f-]{36}$/i;
      if (req.method === "PATCH" && k === "reglages") {  // ?forum=reglages&seuil=..&auto_pub=..&masque=..&quota_jour=..&quota_nouveaux=..
        const v = {};
        for (const [c, lo, hi] of [["seuil", 0, 100], ["auto_pub", 50, 101], ["masque", 1, 50], ["quota_jour", 1, 500], ["quota_nouveaux", 1, 100]])
          if (req.query[c] != null) { const n = Math.round(Number(req.query[c])); if (n >= lo && n <= hi) v[c] = n; }
        if (Object.keys(v).length) await patch("forum_reglages", "id=eq.1", v);
        return res.status(200).json({ ok: true, ...v });
      }
      if (req.method === "PATCH" && (k === "bloquer" || k === "debloquer")) {   // ?forum=bloquer&user=<uuid>&motif=..
        const u = String(req.query.user || ""); if (!U.test(u)) return res.status(400).json({ error: "user" });
        if (k === "bloquer") await rpc("forum_bloquer", { p_user: u, p_motif: String(req.query.motif || "").slice(0, 200) });
        else await del("forum_bloques", `user_id=eq.${u}`);
        return res.status(200).json({ ok: true });
      }
      if (req.method === "PATCH" && (k === "note" || k === "fil")) {             // ?forum=note|fil&id=<uuid>&decision=publier|refuser|masquer|source&motif=..
        const id = String(req.query.id || ""), d = String(req.query.decision || "");
        if (!U.test(id) || !["publier", "refuser", "masquer", "source"].includes(d)) return res.status(400).json({ error: "param" });
        await rpc("forum_moderer", { p_kind: k, p_id: id, p_decision: d, p_motif: String(req.query.motif || d).slice(0, 200) });
        return res.status(200).json({ ok: true });
      }
      if (req.method === "GET") {                       // ?forum=file → la file, avec le contexte de chaque message
        const F = await rpc("admin_forum", {}), B = base();
        const filIds = [...new Set(F.notes.filter((n) => n.cible.startsWith("fil:")).map((n) => n.cible.slice(4)))];
        const titres = filIds.length ? Object.fromEntries((await select("forum_fils", `select=id,titre&id=in.(${filIds.join(",")})`).catch(() => [])).map((f) => [f.id, f.titre])) : {};
        const { pointText } = await import("./notes.js");
        F.notes = F.notes.map((n) => {
          if (n.cible.startsWith("fil:")) return { ...n, ou: "Discussion · " + (titres[n.cible.slice(4)] || "?") };
          const m = B.byId[n.cible];
          return { ...n, ou: m ? `${B.candidats[m.P]?.cand || m.P} · ${m.t}` : n.cible, point: pointText(n.cible, n.anchor) };
        });
        F.fils = F.fils.map((f) => ({ ...f, liens_txt: (f.liens || []).map((l) => l[0] === "m" ? (B.byId[l[1]]?.t || l[1]) : l[0] === "P" ? (B.candidats[l[1]]?.cand || l[1]) : "#" + l[1]) }));
        return res.status(200).json(F);
      }
      return res.status(400).json({ error: "forum" });
    }
    if (req.method === "PATCH") {                     // ?remarque=<id>&statut=traite|nouveau|rejete
      const id = Number(req.query?.remarque), st = String(req.query?.statut || "");
      if (!id || !["traite", "nouveau", "rejete"].includes(st)) return res.status(400).json({ error: "param" });
      await patch("remarques", `id=eq.${id}`, { statut: st });
      return res.status(200).json({ ok: true });
    }
    if (req.method === "DELETE") {
      const id = String(req.query?.fiche || "");
      if (!/^[a-z0-9-]{2,160}$/.test(id)) return res.status(400).json({ error: "id" });
      await del("fiches", `id=eq.${id}`);
      return res.status(200).json({ ok: true });
    }
    const B = base();
    if (req.query?.vue === "mesures") {               // ?vue=mesures → toutes les propositions + état de leur fiche
      const gen = await select("fiches", "select=id,created_at&limit=5000").catch(() => []);
      const G = Object.fromEntries(gen.map((f) => [f.id, f.created_at]));
      return res.status(200).json({ mesures: B.mesures.map((m) => ({ id: m.id, P: m.P, cand: B.candidats[m.P]?.cand || m.P, t: m.t, s: m.section,
        f: B.fiches[m.id] ? "base" : G[m.id] ? "gen" : null, d: G[m.id] || null })) });
    }
    if (req.query?.voir) {                             // ?voir=<id> → la mesure complète et sa fiche
      const id = String(req.query.voir); const m = B.byId[id]; if (!m) return res.status(404).json({ error: "inconnue" });
      let fiche = B.fiches[id] || null, origine = fiche ? "base" : null;
      if (!fiche) { const r = await select("fiches", `select=data,created_at&id=eq.${encodeURIComponent(id)}`).catch(() => []); if (r[0]) { fiche = r[0].data; origine = "gen"; } }
      const rq = await select("remarques", `select=created_at,type,texte,statut&mesure_id=eq.${encodeURIComponent(id)}&order=created_at.desc`).catch(() => []);
      const { _n, ...mm } = m;
      return res.status(200).json({ mesure: { ...mm, cand: B.candidats[m.P]?.cand, nom: B.candidats[m.P]?.nom }, fiche, origine, remarques: rq });
    }
    const info = (id) => { if (id === "_contact") return { t: "Message via « Nous contacter »", cand: "Contact" }; const m = B.byId[id]; return m ? { t: m.t, cand: B.candidats[m.P]?.cand || m.P } : { t: id, cand: "?" }; };
    const d30 = new Date(Date.now() - 31 * 864e5).toISOString().slice(0, 10);
    const toutes = async (table, q) => {             // PostgREST renvoie 1000 lignes max : on pagine
      let out = [];
      for (let off = 0; off < 30000; off += 1000) { const r = await select(table, `${q}&limit=1000&offset=${off}`); out = out.concat(r); if (r.length < 1000) break; }
      return out;
    };
    const [stats, chats, fiches, remarques, visites, flux, fnotes, ffils] = await Promise.all([
      rpc("admin_stats", {}),
      select("chats", "select=created_at,mode,mesure_id,question,reponse&order=created_at.desc&limit=150"),
      select("fiches", "select=id,created_at,data&order=created_at.desc&limit=200"),
      select("remarques", "select=id,created_at,mesure_id,type,texte,source_url,statut,user_id&order=created_at.desc&limit=300").catch(() => []),
      rpc("admin_visites", {}).catch(() => null),         // null tant que migration-004.sql n'a pas été lancée
      toutes("flux", `select=jour,cle,n&jour=gte.${d30}&order=jour.asc,cle.asc`).catch(() => null),   // parcours dans l'app (migration-005)
      toutes("forum_notes", `select=created_at,statut&created_at=gte.${d30}&order=created_at.asc`).catch(() => []),
      toutes("forum_fils", `select=created_at,statut&created_at=gte.${d30}&order=created_at.asc`).catch(() => [])
    ]);
    const parJour = (L) => { const o = {}; L.forEach((x) => { const k = x.created_at.slice(0, 10) + "|" + x.statut; o[k] = (o[k] || 0) + 1; });
      return Object.entries(o).map(([k, n]) => { const [jour, statut] = k.split("|"); return { jour, statut, n }; }); };
    stats.top = (stats.top || []).map((x) => ({ ...x, ...info(x.id) }));
    res.status(200).json({
      stats,
      visites,
      flux,
      forum: { notes: parJour(fnotes), fils: parJour(ffils) },
      chats: chats.map((c) => ({ ...c, mesure: c.mesure_id ? info(c.mesure_id) : null })),
      remarques: remarques.map((r) => ({ ...r, compte: !!r.user_id, user_id: undefined, ...info(r.mesure_id) })),
      fiches: fiches.map((f) => ({ id: f.id, created_at: f.created_at, resume: f.data?.resume, ...info(f.id) })),
      candidats: Object.fromEntries(Object.entries(B.candidats).map(([k, v]) => [k, { cand: v.cand, n: B.mesures.filter((m) => m.P === k).length }]))
    });
  } catch (e) {
    res.status(500).json({ error: "erreur", detail: String(e.message || e).slice(0, 300) });
  }
}
