-- Swipe 2027 — migration 6 : notes de lecteurs et forum (vraie version).
-- À coller dans Supabase > SQL Editor > New query > Run. Sans danger si on la relance.
-- Tout passe par le serveur (/api/notes, /api/admin) avec la clé service : aucune policy, le navigateur n'accède jamais directement à ces tables.

-- 1. Les notes (sur un point d'une carte) et les messages (dans une discussion), dans une seule table
create table if not exists public.forum_notes (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  user_id uuid not null references auth.users(id) on delete cascade,
  pseudo text not null,
  cible text not null,                       -- id d'une mesure, ou « fil:<uuid> » pour une discussion
  anchor text not null default '',           -- point de la carte : c0, c1… (Concrètement), pq (Pourquoi), k0… (critiques) ; vide dans une discussion
  parent uuid references public.forum_notes(id) on delete cascade,   -- réponse à une note
  type text not null default 'analyse' check (type in ('source','analyse','avis','question')),
  side text check (side in ('pour','contre')),
  texte text not null check (char_length(texte) between 2 and 3000),
  url text check (url is null or url ~ '^https?://'),
  statut text not null default 'attente' check (statut in ('attente','publie','refuse','masque')),
  score int,                                 -- note de qualité (interne, jamais montrée au lecteur)
  eval jsonb,                                -- détail de l'évaluation : critères, alertes, avis pour le modérateur
  motif text,                                -- raison d'un refus / d'une demande de source
  votes int not null default 0,
  signalements int not null default 0,
  publie_le timestamptz,
  modere_le timestamptz
);
create index if not exists forum_notes_cible on public.forum_notes (cible, statut);
create index if not exists forum_notes_user on public.forum_notes (user_id, created_at desc);
create index if not exists forum_notes_file on public.forum_notes (statut, created_at);

-- 2. Les discussions (forum)
create table if not exists public.forum_fils (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  user_id uuid not null references auth.users(id) on delete cascade,
  pseudo text not null,
  titre text not null check (char_length(titre) between 8 and 160),
  texte text not null check (char_length(texte) between 2 and 5000),
  url text check (url is null or url ~ '^https?://'),
  liens jsonb not null default '[]'::jsonb,  -- [["th","retraites"],["P","LFI"],["m","<id mesure>"]]
  statut text not null default 'attente' check (statut in ('attente','publie','refuse','masque')),
  score int, eval jsonb, motif text,
  votes int not null default 0,
  signalements int not null default 0,
  publie_le timestamptz, modere_le timestamptz
);
create index if not exists forum_fils_statut on public.forum_fils (statut, created_at);

-- 3. Votes « utile » (+1, ou -1 pour « pas utile » dans le forum), signalements, suivis, notifications, comptes bloqués, réglages
create table if not exists public.forum_votes (user_id uuid not null references auth.users(id) on delete cascade, objet uuid not null, valeur int not null default 1 check (valeur in (-1,1)), created_at timestamptz not null default now(), primary key (user_id, objet));
create table if not exists public.forum_signalements (user_id uuid not null references auth.users(id) on delete cascade, objet uuid not null, motif text, created_at timestamptz not null default now(), primary key (user_id, objet));
create table if not exists public.forum_suivis (user_id uuid not null references auth.users(id) on delete cascade, cible text not null, created_at timestamptz not null default now(), primary key (user_id, cible));
create table if not exists public.forum_notifs (
  id bigserial primary key, user_id uuid not null references auth.users(id) on delete cascade, created_at timestamptz not null default now(),
  type text not null,            -- publie · reponse · nouveau · source · refuse
  cible text, anchor text, acteur text, objet uuid, lu boolean not null default false);
create index if not exists forum_notifs_user on public.forum_notifs (user_id, created_at desc);
create table if not exists public.forum_bloques (user_id uuid primary key references auth.users(id) on delete cascade, created_at timestamptz not null default now(), motif text);
create table if not exists public.forum_reglages (
  id int primary key default 1 check (id = 1),
  seuil int not null default 0,          -- sous ce score, refus automatique (0 = jamais : tout passe par la file)
  auto_pub int not null default 101,     -- à partir de ce score, publication directe (101 = jamais)
  masque int not null default 3,         -- nombre de signalements qui masquent un message publié
  quota_jour int not null default 20,    -- messages par jour et par compte
  quota_nouveaux int not null default 3  -- … pour un compte de moins de 7 jours
);
insert into public.forum_reglages (id) values (1) on conflict do nothing;

alter table public.forum_notes enable row level security;
alter table public.forum_fils enable row level security;
alter table public.forum_votes enable row level security;
alter table public.forum_signalements enable row level security;
alter table public.forum_suivis enable row level security;
alter table public.forum_notifs enable row level security;
alter table public.forum_bloques enable row level security;
alter table public.forum_reglages enable row level security;

-- 4. Voter (bascule) : renvoie le nouveau total
create or replace function public.forum_vote(p_user uuid, p_objet uuid, p_valeur int default 1) returns int
language plpgsql security definer set search_path = public as $$
declare old int; delta int; tot int;
begin
  select valeur into old from forum_votes where user_id = p_user and objet = p_objet;
  if old is null then insert into forum_votes(user_id, objet, valeur) values (p_user, p_objet, p_valeur); delta := p_valeur;
  elsif old = p_valeur then delete from forum_votes where user_id = p_user and objet = p_objet; delta := -old;
  else update forum_votes set valeur = p_valeur where user_id = p_user and objet = p_objet; delta := p_valeur - old; end if;
  update forum_notes set votes = votes + delta where id = p_objet returning votes into tot;
  if tot is null then update forum_fils set votes = votes + delta where id = p_objet returning votes into tot; end if;
  return coalesce(tot, 0);
end $$;

-- 5. Signaler : au-delà du seuil réglé, le message publié est masqué en attendant une revue
create or replace function public.forum_signaler(p_user uuid, p_objet uuid, p_motif text) returns void
language plpgsql security definer set search_path = public as $$
declare lim int;
begin
  insert into forum_signalements(user_id, objet, motif) values (p_user, p_objet, left(p_motif, 60)) on conflict do nothing;
  if not found then return; end if;
  select masque into lim from forum_reglages where id = 1;
  update forum_notes set signalements = signalements + 1, statut = case when statut = 'publie' and signalements + 1 >= lim then 'masque' else statut end where id = p_objet;
  update forum_fils set signalements = signalements + 1, statut = case when statut = 'publie' and signalements + 1 >= lim then 'masque' else statut end where id = p_objet;
end $$;

-- 6. Décision de modération + notifications (auteur, auteur de la note à laquelle on répond, personnes qui suivent)
create or replace function public.forum_moderer(p_kind text, p_id uuid, p_decision text, p_motif text default null) returns void
language plpgsql security definer set search_path = public as $$
declare n forum_notes; f forum_fils; st text; par_user uuid;
begin
  st := case p_decision when 'publier' then 'publie' when 'masquer' then 'masque' else 'refuse' end;
  if p_kind = 'fil' then
    update forum_fils set statut = st, motif = p_motif, modere_le = now(), publie_le = case when st = 'publie' then coalesce(publie_le, now()) else publie_le end
      where id = p_id returning * into f;
    if f.id is null then return; end if;
    if p_decision = 'publier' then insert into forum_notifs(user_id, type, cible, objet) values (f.user_id, 'publie', 'fil:' || f.id, f.id);
      insert into forum_suivis(user_id, cible) values (f.user_id, 'fil:' || f.id) on conflict do nothing;
    elsif p_decision = 'source' then insert into forum_notifs(user_id, type, cible, objet) values (f.user_id, 'source', 'fil:' || f.id, f.id); end if;
    return;
  end if;
  update forum_notes set statut = st, motif = p_motif, modere_le = now(), publie_le = case when st = 'publie' then coalesce(publie_le, now()) else publie_le end
    where id = p_id returning * into n;
  if n.id is null then return; end if;
  if p_decision = 'publier' then
    insert into forum_notifs(user_id, type, cible, anchor, objet) values (n.user_id, 'publie', n.cible, n.anchor, n.id);
    if n.parent is not null then
      select user_id into par_user from forum_notes where id = n.parent;
      if par_user is not null and par_user <> n.user_id then insert into forum_notifs(user_id, type, cible, anchor, acteur, objet) values (par_user, 'reponse', n.cible, n.anchor, n.pseudo, n.id); end if;
    end if;
    insert into forum_notifs(user_id, type, cible, anchor, acteur, objet)
      select s.user_id, 'nouveau', n.cible, n.anchor, n.pseudo, n.id from forum_suivis s
      where s.cible = n.cible and s.user_id <> n.user_id and s.user_id is distinct from par_user;
  elsif p_decision = 'source' then
    insert into forum_notifs(user_id, type, cible, anchor, objet) values (n.user_id, 'source', n.cible, n.anchor, n.id);
  end if;
end $$;

-- 7. Le forum en un coup d'œil : discussions publiées + mesures commentées (avec la note la plus utile)
create or replace function public.forum_resume() returns jsonb
language sql security definer set search_path = public as $$
  select jsonb_build_object(
    'fils', coalesce((select jsonb_agg(jsonb_build_object('id', f.id, 'titre', f.titre, 'pseudo', f.pseudo, 'texte', f.texte, 'url', f.url, 'liens', f.liens,
        'votes', f.votes, 'publie_le', f.publie_le,
        'n', (select count(*) from forum_notes x where x.cible = 'fil:' || f.id and x.statut = 'publie')) order by f.publie_le desc)
      from forum_fils f where f.statut = 'publie'), '[]'::jsonb),
    'cartes', coalesce((select jsonb_agg(c order by (c->>'last') desc) from (
      select jsonb_build_object('cible', cible, 'n', count(*), 'v', sum(votes), 'last', max(publie_le),
        'top', (select jsonb_build_object('u', t.pseudo, 't', t.texte) from forum_notes t where t.cible = x.cible and t.statut = 'publie' and t.parent is null and t.type <> 'avis' order by t.votes desc, t.publie_le desc limit 1)) c
      from forum_notes x where statut = 'publie' and cible not like 'fil:%' group by cible order by max(publie_le) desc limit 300) z), '[]'::jsonb)) $$;

-- 8. « Mon activité » : notifications, mes messages (tous statuts), ce que je suis
create or replace function public.forum_moi(p_user uuid) returns jsonb
language sql security definer set search_path = public as $$
  select jsonb_build_object(
    'notifs', coalesce((select jsonb_agg(to_jsonb(n) order by n.created_at desc) from (select id, created_at, type, cible, anchor, acteur, objet, lu from forum_notifs where user_id = p_user order by created_at desc limit 60) n), '[]'::jsonb),
    'notes', coalesce((select jsonb_agg(to_jsonb(n) order by n.created_at desc) from (select id, created_at, cible, anchor, parent, type, side, texte, url, statut, pseudo,
        (select count(*) from forum_notes r where r.parent = forum_notes.id and r.statut = 'publie') as reponses
        from forum_notes where user_id = p_user order by created_at desc limit 80) n), '[]'::jsonb),
    'fils', coalesce((select jsonb_agg(to_jsonb(f) order by f.created_at desc) from (select id, created_at, titre, texte, statut, liens, pseudo from forum_fils where user_id = p_user order by created_at desc limit 30) f), '[]'::jsonb),
    'suivis', coalesce((select jsonb_agg(cible order by created_at desc) from forum_suivis where user_id = p_user), '[]'::jsonb)) $$;

-- 9. Nombre de messages postés aujourd'hui par un compte (quota)
create or replace function public.forum_du_jour(p_user uuid) returns int
language sql security definer set search_path = public as $$
  select ((select count(*) from forum_notes where user_id = p_user and created_at > now() - interval '1 day')
        + (select count(*) from forum_fils where user_id = p_user and created_at > now() - interval '1 day'))::int $$;

-- 10. La file de modération (admin)
create or replace function public.admin_forum() returns jsonb
language sql security definer set search_path = public as $$
  select jsonb_build_object(
    'notes', coalesce((select jsonb_agg(to_jsonb(n) order by n.score asc nulls first, n.created_at) from (
       select id, created_at, user_id, pseudo, cible, anchor, parent, type, side, texte, url, statut, score, eval, signalements,
         (select texte from forum_notes p where p.id = forum_notes.parent) as parent_texte,
         (select count(*) from forum_notes o where o.user_id = forum_notes.user_id and o.statut = 'publie') as auteur_publies,
         exists(select 1 from forum_bloques b where b.user_id = forum_notes.user_id) as bloque
       from forum_notes where statut = 'attente' or (statut in ('publie','masque') and signalements > 0) order by created_at limit 300) n), '[]'::jsonb),
    'fils', coalesce((select jsonb_agg(to_jsonb(f) order by f.created_at) from (
       select id, created_at, user_id, pseudo, titre, texte, url, liens, statut, score, eval, signalements from forum_fils
       where statut = 'attente' or (statut in ('publie','masque') and signalements > 0) order by created_at limit 100) f), '[]'::jsonb),
    'stats', jsonb_build_object(
       'attente', (select count(*) from forum_notes where statut = 'attente') + (select count(*) from forum_fils where statut = 'attente'),
       'publies7', (select count(*) from forum_notes where statut = 'publie' and publie_le > now() - interval '7 days') + (select count(*) from forum_fils where statut = 'publie' and publie_le > now() - interval '7 days'),
       'refuses7', (select count(*) from forum_notes where statut = 'refuse' and modere_le > now() - interval '7 days') + (select count(*) from forum_fils where statut = 'refuse' and modere_le > now() - interval '7 days'),
       'signales', (select count(*) from forum_notes where signalements > 0 and statut in ('publie','masque')) + (select count(*) from forum_fils where signalements > 0 and statut in ('publie','masque')),
       'bloques', (select count(*) from forum_bloques)),
    'reglages', (select to_jsonb(r) from forum_reglages r where id = 1)) $$;

-- 11. Bloquer un compte : il ne peut plus publier, et ses messages en attente sont refusés
create or replace function public.forum_bloquer(p_user uuid, p_motif text) returns void
language sql security definer set search_path = public as $$
  insert into forum_bloques(user_id, motif) values (p_user, p_motif) on conflict (user_id) do update set motif = excluded.motif;
  update forum_notes set statut = 'refuse', motif = 'bloque', modere_le = now() where user_id = p_user and statut = 'attente';
  update forum_fils set statut = 'refuse', motif = 'bloque', modere_le = now() where user_id = p_user and statut = 'attente'; $$;
