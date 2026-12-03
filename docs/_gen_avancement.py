# -*- coding: utf-8 -*-
"""Genere avancement_willy.pdf - point d'etape equipe CampusBot (backend, Willy)."""
import os, glob
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "avancement_willy.pdf")

F = FB = FI = "Helvetica"
for cand in glob.glob(r"C:\Windows\Fonts\*ara*.ttf"):
    base = os.path.basename(cand).lower().replace(".ttf", "")
    try:
        pdfmetrics.registerFont(TTFont(base, cand))
        F = base
        break
    except Exception:
        continue

INK      = colors.HexColor("#1c2430")
INK_SOFT = colors.HexColor("#4a5568")
ACCENT   = colors.HexColor("#0b5fa5")
ACCENT_D = colors.HexColor("#084a82")
OKGREEN  = colors.HexColor("#1f8a4c")
AMBER    = colors.HexColor("#b45309")
RED      = colors.HexColor("#b91c1c")
LINE     = colors.HexColor("#d5dce4")
BG_SOFT  = colors.HexColor("#f3f6f9")

W, H = A4
MARGIN = 14 * mm
c = canvas.Canvas(OUT, pagesize=A4)


def page_footer(n):
    c.setFillColor(INK_SOFT)
    c.setFont(F, 8)
    c.drawString(MARGIN, 9 * mm, "CampusBot - Point d'avancement / Willy (backend, pipeline RAG)")
    c.drawRightString(W - MARGIN, 9 * mm, "Page %d / 4" % n)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(MARGIN, 12 * mm, W - MARGIN, 12 * mm)


def title(n):
    c.setFillColor(ACCENT)
    c.setFont(FB, 20)
    c.drawString(MARGIN, H - 22 * mm, "Avancement CampusBot")
    c.setFillColor(INK_SOFT)
    c.setFont(F, 10)
    c.drawString(MARGIN, H - 27 * mm,
                 "Point d'etape equipe - backend & pipeline RAG - 1er decembre 2026")
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2)
    c.line(MARGIN, H - 30 * mm, W - MARGIN, H - 30 * mm)
    page_footer(n)
    return H - 34 * mm


def heading(y, text):
    c.setFillColor(ACCENT_D)
    c.setFont(FB, 12.5)
    c.drawString(MARGIN, y, text)
    return y - 2 * mm


# ============ PAGE 1 ============
y = title(1)
c.setFont(FB, 13)
c.setFillColor(INK)
c.drawString(MARGIN, y, "Résumé exécutif")
y -= 10 * mm
intro = [
    "Où en est le périmètre backend de CampusBot, sur les tâches de Willy",
    "(squelette du dépôt, pipeline Gemini et pipeline RAG). Le contrat API v1 et le",
    "schéma de base ont été gelés au J1 ; le squelette Django et le smoke test Gemini",
    "sont livrés ; le module RAG est en cours ; l'endpoint de question reste à monter.",
]
for line in intro:
    c.setFillColor(INK)
    c.setFont(F, 10.5)
    c.drawString(MARGIN, y, line)
    y -= 6 * mm

y -= 2 * mm
y = heading(y, "Tableau de bord")
items = [
    ("J1-01  Squelette Django", "Terminé", OKGREEN),
    ("J1-02  Clé Google + smoke test Gemini", "Terminé", OKGREEN),
    ("J2-01  Module RAG (embeddings, prompts, guards, pipeline)", "En cours", AMBER),
    ("J3-03  Endpoint POST /chat/messages/", "À faire", RED),
]
for label, status, col in items:
    c.setFillColor(col)
    c.circle(MARGIN + 4 * mm, y - 1.5 * mm, 1.6 * mm, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont(F, 10.5)
    c.drawString(MARGIN + 10 * mm, y - 4.5 * mm, label)
    c.setFillColor(col)
    c.setFont(FB, 10.5)
    c.drawRightString(W - MARGIN - 2 * mm, y - 4.5 * mm, status)
    y -= 8 * mm

y -= 4 * mm
c.setFont(FB, 9.5)
c.setFillColor(INK_SOFT)
c.drawString(MARGIN, y, "3 chiffres clés")
y -= 8 * mm
stats = [
    ("9", ["tables schématisées", "(PostgreSQL + pgvector)"]),
    ("768", ["dimensions d'embedding", "(index HNSW en place)"]),
    ("5", ["apps Django créées", "(auth, faq, conversations, rag, documents)"]),
]
boxw = (W - 2 * MARGIN) / 3 - 4 * mm
for i, (big, cap) in enumerate(stats):
    bx = MARGIN + i * (boxw + 4 * mm)
    c.setFillColor(BG_SOFT)
    c.roundRect(bx, y - 12 * mm, boxw, 12 * mm, 2 * mm, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.setFont(FB, 18)
    c.drawString(bx + 4 * mm, y - 7 * mm, big)
    c.setFillColor(INK_SOFT)
    c.setFont(F, 7.5)
    for j, ln in enumerate(cap):
        c.drawString(bx + 4 * mm, y - 9.5 * mm - j * 4 * mm, ln)
c.showPage()

# ============ PAGE 2 ============
y = title(2)
c.setFont(FB, 13)
c.setFillColor(INK)
c.drawString(MARGIN, y, "Les 3 branches à merger et leur contenu")
y -= 9 * mm
branches = [
    ("skeleton", "J1-01 - Terminée",
     ["Tag v0.1-skeleton sur main",
      "Squelette Django : settings par variables d'env, apps vides, modèle User personnalisé (CDC §E)",
      "DRF + simplejwt + spectacular ; docker-compose PostgreSQL + pgvector ; .env.example",
      "README de démarrage"],
     "Un autre membre clone, lance docker compose up puis migrate en < 15 min.", OKGREEN),
    ("j1-gemini", "J1-02 - Terminée",
     ["Création de la clé Google AI",
      "script smoke_gemini.py : 1 embedding + 1 génération",
      "DECISIONS.md : identifiants exacts des modèles, dimension réelle (confirmation 768), quotas observés"],
     "Embedding de 768 valeurs obtenu ; génération Flash en français ; décision prise au J1 13:00.", OKGREEN),
    ("j2-rag", "J2-01 - En cours",
     ["Module rag/ : embeddings.py, prompts.py (CDC §D.4), guards.py (prétraitement + vérif. citations), pipeline.py",
      "Injection de dépendances ; tests unitaires avec faux ; 1 appel réel Gemini"],
     "≥ 15 tests unitaires verts ; un appel réel renvoie un texte avec citations sur contexte factice.", AMBER),
]
for name, status, commits, crit, col in branches:
    c.setFillColor(col)
    c.circle(MARGIN + 3 * mm, y + 1 * mm, 1.8 * mm, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont(FB, 11.5)
    c.drawString(MARGIN + 8 * mm, y - 1 * mm, "Branch " + name)
    c.setFont(F, 10)
    c.setFillColor(INK_SOFT)
    c.drawRightString(W - MARGIN, y - 1 * mm, status)
    y -= 8 * mm
    for cm in commits:
        c.setFillColor(ACCENT)
        c.circle(MARGIN + 4 * mm, y - 3 * mm, 1.3 * mm, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont(F, 9.5)
        c.drawString(MARGIN + 9 * mm, y - 4.5 * mm, cm)
        y -= 5.5 * mm
    y -= 3 * mm
    c.setFont(F, 9)
    c.setFillColor(INK_SOFT)
    c.drawString(MARGIN + 9 * mm, y, "Critère de validation : " + crit)
    y -= 13 * mm
c.showPage()

# ============ PAGE 3 ============
y = title(3)
c.setFont(FB, 13)
c.setFillColor(INK)
c.drawString(MARGIN, y, "Ce qu'il reste à faire")
y -= 10 * mm


def bullets(y, lines):
    for t in lines:
        c.setFillColor(ACCENT)
        c.circle(MARGIN + 3 * mm, y - 3.5 * mm, 1.3 * mm, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont(F, 10)
        c.drawString(MARGIN + 9 * mm, y - 5 * mm, t)
        y -= 6.5 * mm
    return y - 4 * mm


y = heading(y, "J3-03 - Endpoint de question (chemin critique)")
y = bullets(y, [
    "POST /conversations/{id}/messages/ : validation, appel du pipeline RAG réel, enregistrement atomique",
    "(messages, sources avec copie d'affichage, journal), mapping des erreurs 400 / 404 / 503.",
    "Dépend de J2-01 (pipeline), J2-02 (retriever), J2-06 (CRUD conversations) et J3-01 (record_query_log).",
    "Critère : une question présente dans le corpus renvoie 201 avec sources (CA-4.1 à CA-4.4)."])
y = heading(y, "Intégration (J3-02 / J3-07)")
y = bullets(y, [
    "Ingestion de tout le corpus via ingest_folder + manifest ; base peuplée (J3-02, MICHEL).",
    "Bug bash RAG (J3-07) : 20 questions variées via curl puis via l'app, anomalies priorisées P1/P2/P3."])
y = heading(y, "Tests")
y = bullets(y, [
    "Unitaires RAG (Willy) ; tests API de l'endpoint question (Willy) ; retrieval sur vecteurs synthétiques.",
    "Intégration ingestion vers recherche vers réponse ; limitation 429 (EKUMENE) ; test manuel sur appareil."])
c.setFillColor(BG_SOFT)
c.roundRect(MARGIN, y - 13 * mm, W - 2 * MARGIN, 13 * mm, 2 * mm, stroke=0, fill=1)
c.setFillColor(ACCENT_D)
c.setFont(FB, 9.5)
c.drawString(MARGIN + 4 * mm, y - 6 * mm,
             "Jalon M1 (fin J3) : question réelle vers réponse sourcée par curl ; l'app utilise l'auth réelle.")
c.setFillColor(INK_SOFT)
c.setFont(F, 9)
c.drawString(MARGIN + 4 * mm, y - 10 * mm,
             "M2 (fin J4) : parcours de bout en bout sur téléphone réel + premier APK.")
c.showPage()

# ============ PAGE 4 ============
y = title(4)
c.setFont(FB, 13)
c.setFillColor(INK)
c.drawString(MARGIN, y, "Risques et décisions à trancher")
y -= 10 * mm
y = heading(y, "À valider (contrat API, marqueur D-xx)")
y -= 2 * mm
risks = [
    ("D-01", "Modèle d'embedding Gemini et dimension",
     "768 par défaut ; un autre modèle = migration + réindexation complète du corpus.", ACCENT),
    ("D-02", "Seuils RAG (top_k, similarité min.)",
     "top_k = 4, similarité min 0,55 ; à calibrer avec les vraies FAQ après le bug bash.", AMBER),
    ("D-04", "Réponse synchrone, sans streaming",
     "Repli faq_fallback si le LLM échoue, plein texte si l'embedding échoue. Streaming (SSE) = nouveau endpoint, impact RN.", ACCENT),
    ("Quotas", "Quotas Google AI (J1-02)",
     "À observer et consigner ; si le quota limite l'ingestion, réduire les lots et ingérer d'abord 2-3 documents (Plan B).", RED),
]
for did, t, d, col in risks:
    c.setFillColor(col)
    c.setFont(FB, 9.5)
    c.drawString(MARGIN + 2 * mm, y, did)
    c.setFillColor(INK)
    c.setFont(FB, 10)
    c.drawString(MARGIN + 18 * mm, y, t)
    y -= 5.5 * mm
    c.setFillColor(INK_SOFT)
    c.setFont(F, 9.5)
    c.drawString(MARGIN + 18 * mm, y, d)
    y -= 11 * mm
y = heading(y, "Décisions déjà prises (consignées dans DECISIONS.md)")
y -= 2 * mm
dec = [
    "P-02 confirmé : colonne vector(768), index HNSW (m=16, ef_construction=64), similarité cosinus.",
    "Repli robuste du pipeline : LLM indisponible vers faq_fallback ; embedding indisponible vers recherche plein texte PostgreSQL.",
    "Embeddings asynchrones (D-03) : embedding_status ready/pending, recalcul à la création/modification de FAQ.",
]
for d in dec:
    c.setFillColor(OKGREEN)
    c.circle(MARGIN + 3 * mm, y - 4 * mm, 1.4 * mm, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont(F, 9.5)
    c.drawString(MARGIN + 9 * mm, y - 5.5 * mm, d)
    y -= 7.5 * mm
c.showPage()
c.save()
print("OK ->", OUT)
