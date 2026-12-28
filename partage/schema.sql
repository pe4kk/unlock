-- La base du partage entre appareils (Cloudflare D1). Un espace par code ; le code lui-même n'est jamais gardé, seulement son empreinte.
CREATE TABLE IF NOT EXISTS espaces (cle TEXT PRIMARY KEY, cree TEXT NOT NULL) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS espaces_cree ON espaces (cree);
CREATE TABLE IF NOT EXISTS fiches (espace TEXT NOT NULL, nom TEXT NOT NULL, contenu TEXT NOT NULL, le TEXT NOT NULL, PRIMARY KEY (espace, nom)) WITHOUT ROWID;
