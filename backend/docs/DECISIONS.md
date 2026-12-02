# Décisions techniques — CampusBot

Ce document consigne les choix de conception liés au backend et au pipeline
RAG. Les valeurs sont celles retenues dans le code ou les contrats disponibles
au 2 décembre 2026. Les résultats d'appels réels à Gemini restent à renseigner
après exécution des scripts de mesure.

## DEC-01 — Modèle d'embedding et dimension

- **Choix :** Google Gemini `text-embedding-004`, vecteurs de 768 dimensions.
- **Motif :** le schéma `faq_embeddings.embedding` utilise `vector(768)` et le
  même modèle doit vectoriser les requêtes et les FAQ.
- **Conséquence :** un changement de modèle ou de dimension nécessite de
  recalculer les embeddings avant de réactiver la recherche vectorielle.

## DEC-02 — Recherche sémantique

- **Choix :** similarité cosinus sur pgvector; examiner au plus quatre FAQ et
  retenir celles dont le score est au moins `0.55`.
- **Motif :** limiter les sources au contexte utile et éviter de générer une
  réponse à partir de résultats trop faibles.
- **Conséquence :** `top_k` et `similarity_min` restent configurables; les
  scores ne sont pas exposés comme une mesure de certitude à l'étudiant.

## DEC-03 — Fraîcheur des embeddings

- **Choix :** conserver séparément l'embedding, le modèle et le hash du contenu
  de la FAQ; calculer son état (`ready` ou `pending`) à partir du hash courant.
- **Motif :** une modification de question ou de réponse invalide l'ancien
  vecteur sans nécessiter un champ de statut faisant doublon.
- **Conséquence :** une FAQ sans embedding courant ne doit pas être présentée
  comme prête pour la recherche vectorielle. Toute réindexation doit être
  traçable.

## DEC-04 — Modèle de génération et contexte

- **Choix :** utiliser `gemini-1.5-flash` pour la génération; limiter
  l'historique transmis aux six derniers messages.
- **Motif :** le contexte documentaire reste la source de vérité, tandis que
  l'historique ne sert qu'à maintenir la cohérence conversationnelle.
- **Conséquence :** le prompt demande une réponse en français, fondée sur les
  FAQ récupérées, avec citations des sources; l'historique ne constitue pas une
  source de faits.

## DEC-05 — Réponse en absence de preuve

- **Choix :** retourner `no_answer` sans génération quand aucun résultat
  pertinent n'est disponible; si la génération échoue avec une FAQ pertinente,
  reprendre le texte de la meilleure FAQ (`faq_fallback`).
- **Motif :** privilégier une réponse vérifiable à une réponse inventée.
- **Conséquence :** l'indisponibilité des embeddings doit pouvoir être traitée
  par la recherche plein texte prévue au contrat; ce chemin doit être vérifié
  avec le retriever réel avant activation en production.

## DEC-06 — Traçabilité des sources

- **Choix :** conserver les FAQ sources associées à chaque réponse et leur
  rang; ne pas exposer le score de similarité dans l'API étudiante.
- **Motif :** permettre l'audit et la calibration sans présenter un score
  interne comme une probabilité de justesse.
- **Conséquence :** chaque citation générée doit correspondre à une source
  réellement fournie au modèle. Le mode strict est documenté avec la décision
  P-13 ci-dessous.

## Journal d'évaluation RAG

Renseigner une ligne par scénario exécuté. Ne pas inscrire de clé API, de
donnée personnelle ou de secret dans ce fichier.

| Date | Commit | Scénario / question anonymisée | Résultat attendu | Mode observé | Sources vérifiées | Verdict / note |
|---|---|---|---|---|---|---|
| À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner |

### Résultats du smoke test Gemini (J1-02)

Exécuter `python backend/scripts/smoke_gemini.py` avec `GEMINI_API_KEY` défini
dans l'environnement. Ne jamais copier la clé dans ce journal.

| Date UTC | Commit | Modèle embedding | Dimension attendue / observée | Modèle génération | Génération non vide | Latence (ms) | Verdict |
|---|---|---|---|---|---|---:|---|
| À renseigner après exécution | À renseigner | `text-embedding-004` | 768 / à mesurer | `gemini-1.5-flash` | À mesurer | À mesurer | En attente |

## J5-03 — Citations et mesure des quotas

### P-13 — Mode strict pour les citations

- **Décision :** `citation_mode="strict"` est le mode par défaut.
- **Règle :** si la réponse cite une source absente des FAQ fournies au modèle,
  ne pas renvoyer cette réponse générée; utiliser le texte de la FAQ pertinente
  la mieux classée (`faq_fallback`).
- **Mode souple :** réservé aux tests comparatifs; ne pas l'activer en
  production sans résultats d'évaluation documentés.
- **Motif :** une citation vérifiable est préférable à une réponse fluide qui
  attribue une information à une source inexistante.

### Relevé du quota Gemini (`quota_probe.py`)

Exécuter le probe avant le gel de la version avec un nombre d'appels choisi
explicitement. Les lignes JSON produites par `python backend/apps/rag/quota_probe.py
--json` peuvent être copiées dans ce tableau. Une clé ou un contenu confidentiel
ne doit jamais être ajouté.

| Date UTC | Commit | Type (embedding/generation) | Modèle | Requêtes | Réussies | Échecs | Erreurs quota | Taux succès | p50 (ms) | p95 (ms) | Conclusion |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| À renseigner après mesure | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | À renseigner | En attente |
