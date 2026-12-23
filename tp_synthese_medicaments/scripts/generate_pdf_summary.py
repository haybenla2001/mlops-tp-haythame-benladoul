import os
import sys
import shutil
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

# ----------------------------------------------------------------------
# 1. Custom Canvas for Professional Header / Footer with Page Numbering
# ----------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, total_pages):
        self.saveState()
        self.setFont("Helvetica-Bold", 7.5)
        self.setFillColor(colors.HexColor("#475569"))

        # Running header on pages > 1
        if self._pageNumber > 1:
            self.drawString(42, 804, "TP DE SYNTHÈSE MLOPS — GUIDE COMPLET DE RÉVISION & QUESTIONS DE SOUTENANCE")
            self.setFont("Helvetica", 7.5)
            self.drawRightString(553, 804, "Projet Médicaments CNOPS · Déploiement IA")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.6)
            self.line(42, 796, 553, 796)

        # Footer on all pages
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(42, 38, 553, 38)
        self.setFont("Helvetica", 7.5)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(42, 27, "Haythame Benladoul · Filière AISD · TP de Synthèse MLOps · Document Officiel de Préparation d'Examen")
        page_str = f"Page {self._pageNumber} sur {total_pages}"
        self.drawRightString(553, 27, page_str)

        self.restoreState()


# ----------------------------------------------------------------------
# 2. Color Palette & Typography
# ----------------------------------------------------------------------
PRIMARY = colors.HexColor("#0F172A")     # Dark Slate Navy
SECONDARY = colors.HexColor("#1E40AF")   # Royal Blue
ACCENT = colors.HexColor("#0284C7")      # Bright Cerulean
SUCCESS = colors.HexColor("#047857")     # Forest Emerald
DANGER = colors.HexColor("#B91C1C")      # Deep Crimson
WARNING_BG = colors.HexColor("#FFFBEB")  # Amber Tint
SUCCESS_BG = colors.HexColor("#F0FDF4")  # Mint Tint
ALERT_BG = colors.HexColor("#FEF2F2")    # Red Tint
INFO_BG = colors.HexColor("#F0F9FF")     # Blue Tint
CARD_BG = colors.HexColor("#F8FAFC")     # Soft Cool Gray
BORDER_COL = colors.HexColor("#CBD5E1")  # Border Gray
TEXT_DARK = colors.HexColor("#1E293B")   # Main Body Text
TEXT_MUTED = colors.HexColor("#64748B")  # Subtext

def get_styles():
    styles = getSampleStyleSheet()

    styles['Normal'].fontName = 'Helvetica'
    styles['Normal'].fontSize = 8.5
    styles['Normal'].leading = 11.5
    styles['Normal'].textColor = TEXT_DARK

    styles.add(ParagraphStyle(
        'CoverBadge',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=SECONDARY,
        spaceAfter=4
    ))

    styles.add(ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=PRIMARY,
        spaceAfter=4
    ))

    styles.add(ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=SECONDARY,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        'PartHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=PRIMARY,
        spaceBefore=8,
        spaceAfter=2,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12.5,
        textColor=SECONDARY,
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'BodyJustify',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11.5,
        alignment=4,
        spaceAfter=4
    ))

    styles.add(ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontSize=8.3,
        leading=11.2,
        leftIndent=10,
        firstLineIndent=-7,
        spaceAfter=2.5
    ))

    styles.add(ParagraphStyle(
        'CalloutTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11.5,
        textColor=PRIMARY,
        spaceAfter=2
    ))

    styles.add(ParagraphStyle(
        'CalloutBody',
        parent=styles['Normal'],
        fontSize=8,
        leading=11,
        textColor=TEXT_DARK
    ))

    styles.add(ParagraphStyle(
        'QuestionTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.8,
        leading=11.8,
        textColor=PRIMARY,
        spaceAfter=2
    ))

    styles.add(ParagraphStyle(
        'AnswerBody',
        parent=styles['Normal'],
        fontSize=8,
        leading=10.8,
        textColor=TEXT_DARK,
        spaceAfter=2
    ))

    styles.add(ParagraphStyle(
        'OralTip',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.8,
        leading=10.5,
        textColor=SUCCESS
    ))

    styles.add(ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white,
        alignment=1
    ))

    styles.add(ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontSize=7.5,
        leading=9.8,
        textColor=TEXT_DARK
    ))

    styles.add(ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.8,
        textColor=TEXT_DARK
    ))

    styles.add(ParagraphStyle(
        'TableCellCenter',
        parent=styles['Normal'],
        fontSize=7.5,
        leading=9.8,
        textColor=TEXT_DARK,
        alignment=1
    ))

    styles.add(ParagraphStyle(
        'CodeText',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7,
        leading=8.8,
        textColor=colors.HexColor("#0F172A")
    ))

    return styles


styles = get_styles()

# ----------------------------------------------------------------------
# 3. Helper Flowables
# ----------------------------------------------------------------------
CONTENT_WIDTH = 511  # 595 - 42*2 = 511

def make_callout(title_text, body_paragraphs, bg_color=CARD_BG, border_color=BORDER_COL, title_color=PRIMARY, icon="📌"):
    flowables = []
    if title_text:
        flowables.append(Paragraph(f"<b>{icon} {title_text}</b>", ParagraphStyle(
            'CT', parent=styles['CalloutTitle'], textColor=title_color
        )))
    for p in body_paragraphs:
        flowables.append(Paragraph(p, styles['CalloutBody']))
        flowables.append(Spacer(1, 1.5))

    t = Table([[flowables]], colWidths=[CONTENT_WIDTH])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_color),
        ('BOX', (0,0), (-1,-1), 0.7, border_color),
        ('LINEBEFORE', (0,0), (-1,-1), 3.5, title_color),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 7),
        ('RIGHTPADDING', (0,0), (-1,-1), 7),
    ]))
    return t

def make_qa(num_str, category_badge, question, answer_points, oral_tip=""):
    elements = []
    header_html = f"<font color='#0284C7'><b>[{category_badge}] QUESTION {num_str} :</b></font> <b>{question}</b>"
    elements.append(Paragraph(header_html, styles['QuestionTitle']))
    elements.append(Spacer(1, 1.5))

    for pt in answer_points:
        elements.append(Paragraph(f"• {pt}", styles['AnswerBody']))

    if oral_tip:
        elements.append(Spacer(1, 1))
        tip_html = f"💡 <b>Conseil Soutenance / Réponse Flash :</b> <i>{oral_tip}</i>"
        elements.append(Paragraph(tip_html, styles['OralTip']))

    t = Table([[elements]], colWidths=[CONTENT_WIDTH])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
        ('BOX', (0,0), (-1,-1), 0.6, BORDER_COL),
        ('LINEBEFORE', (0,0), (-1,-1), 3, SECONDARY),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 7),
        ('RIGHTPADDING', (0,0), (-1,-1), 7),
    ]))
    return t

def part_banner(number_str, title_str):
    p = Paragraph(f"<b><font size='8' color='#0284C7'>PARTIE {number_str.upper()}</font></b><br/><b><font size='11.5' color='#0F172A'>{title_str.upper()}</font></b>", styles['PartHeader'])
    line = HRFlowable(width="100%", thickness=1.2, color=SECONDARY, spaceBefore=2, spaceAfter=6)
    return [p, line]


# ----------------------------------------------------------------------
# 4. Assemble Complete Document
# ----------------------------------------------------------------------
def build_pdf():
    pdf_filename = "RESUME_ET_QUESTIONS_REFLEXION_TP_SYNTHESE.pdf"
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=42,
        bottomMargin=42
    )

    story = []

    # ==================================================================
    # PAGE 1 : EN-TÊTE + CONTEXTE + PHASE A + DÉBUT BENCHMARK
    # ==================================================================
    story.append(Paragraph("MÉMO OFFICIEL DE RÉVISION · DÉPLOIEMENT D'APPLICATIONS INTELLIGENTES · MLOPS", styles['CoverBadge']))
    story.append(Paragraph("RÉSUMÉ COMPLET DU TP DE SYNTHÈSE & QUESTIONS DE SOUTENANCE", styles['CoverTitle']))
    story.append(Paragraph("Industrialisation complète : Des données CNOPS au microservice HTTP validé et sécurisé", styles['CoverSubtitle']))

    # Metadata Table
    meta_data = [
        [
            Paragraph("<b>Auteur :</b> Haythame Benladoul", styles['TableCell']),
            Paragraph("<b>Formation :</b> Ingénierie IA & Big Data (AISD)", styles['TableCell']),
            Paragraph("<b>Date :</b> 20 Octobre 2026", styles['TableCell'])
        ],
        [
            Paragraph("<b>Module :</b> MLOps / Déploiement IA", styles['TableCell']),
            Paragraph("<b>Stack :</b> MLflow 3.17 · scikit-learn · DVC", styles['TableCell']),
            Paragraph("<b>Dépôt :</b> tp-mlops / tp_synthese", styles['TableCell'])
        ]
    ]
    meta_table = Table(meta_data, colWidths=[170, 170, 171])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F1F5F9")),
        ('BOX', (0,0), (-1,-1), 0.7, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.4, BORDER_COL),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 5))

    # Executive Overview
    exec_text = [
        "<b>Objectif du document :</b> Fournir une synthèse rigoureuse et exhaustive de l'ensemble des travaux du TP de synthèse MLOps (données réelles marocaines CNOPS 2014, feature engineering de groupe, benchmark multi-algorithmes, pipeline modulaire orchestré avec seuil bloquant CI/CD, registre de modèles avec alias, et inférence HTTP avec protection par signature), accompagnée de <b>17 questions de réflexion approfondies</b> avec réponses types et conseils percutants pour la soutenance orale.",
        "<b>Cycle de maturité MLOps démontré :</b> Expérimentation (MLflow Tracking) ➔ Reproductibilité & Garde-fou (Pipeline & params.yaml) ➔ Gouvernance & Serving (Registry, Alias, Rollback, Serveur HTTP sécurisé)."
    ]
    story.append(make_callout("SYNTHÈSE EXÉCUTIVE DU PROJET", exec_text, bg_color=INFO_BG, border_color=colors.HexColor("#BAE6FD"), title_color=SECONDARY, icon="🎯"))
    story.append(Spacer(1, 6))

    # Part I Banner
    story.extend(part_banner("I", "Résumé Détaillé des Réalisations du TP de Synthèse"))

    story.append(Paragraph("1. Contexte Métier, Données CNOPS & Feature Engineering Stratégique (Phase A)", styles['SectionH2']))
    story.append(Paragraph(
        "Le projet s'appuie sur le référentiel des médicaments commercialisés publié par la CNOPS sur <i>data.gov.ma</i>. Mission : classifier automatiquement chaque médicament en <b>Générique (classe 1)</b> ou <b>Princeps (classe 0)</b> à partir de ses caractéristiques économiques, galéniques et réglementaires.",
        styles['BodyJustify']
    ))

    phase_a_bullets = [
        "<b>Contrôle d'intégrité :</b> 5 917 lignes et 12 colonnes. Empreinte MD5 conforme (<code>68a57c72d5eeb4c5256fba3322393d32</code>, 530 243 octets).",
        "<b>Équilibre parfait de la cible :</b> 3 031 Princeps (51,23 %) et 2 886 Génériques (48,77 %). Aucun biais de classe majoritaire, rendant le F1 directement représentatif.",
        "<b>Distribution dissymétrique des prix :</b> Le Prix Public (PPV) a une médiane de 65,40 DH mais une moyenne de 315,00 DH et un max extrême à 38 480,00 DH.",
        "<b>Nettoyage & typage strict :</b> Conversion des taux de remboursement (<code>'70%'</code>, <code>'0%'</code>) en float (0.70 et 0.0). Traitement des 765 dosages composites textuels par <code>pd.to_numeric(errors='coerce')</code> avec imputation sécurisée à 0.0.",
        "<b>Ratios économiques :</b> <code>marge_ph = PPV - PH</code> (marge de distribution), <code>diff_ppv_br = PPV - PRIX_BR</code> (reste à charge patient), et ratio sécurisé <code>ratio_br_ppv = PRIX_BR / (PPV + 1.0)</code> protégeant contre toute division par zéro.",
        "<b>La variable décisive de concurrence (<code>nb_presentations_dci</code>) :</b> Compte du nombre de spécialités partageant la même molécule active (DCI). <i>Justification métier :</i> Une molécule sous brevet (princeps) est seule sur le marché ; dès la chute du brevet, de multiples laboratoires génériqueurs s'engouffrent sur la DCI. <b>Cette variable fait bondir le score F1 de 0,72 à plus de 0,82</b> (franchissant le seuil imposé de 0,75)."
    ]
    for b in phase_a_bullets:
        story.append(Paragraph(f"• {b}", styles['BulletCustom']))
    story.append(Spacer(1, 4))

    # ==================================================================
    # PAGE 2 : BENCHMARK (PHASE B) + PIPELINE (PHASE C) + REGISTRE & SERVING (PHASE D) + DÉFIS
    # ==================================================================
    story.append(PageBreak())

    story.append(Paragraph("2. Comparaison des Algorithmes & Tracking Expérimental (Phase B - TP 1)", styles['SectionH2']))
    story.append(Paragraph(
        "Sous la contrainte stricte d'interdiction de <code>RandomForest</code> et <code>LightGBM</code>, 6 modèles de 4 familles ont été entraînés sur un découpage fixe (train: 4 437, test: 1 480, random_state=42) sous l'expérience MLflow <code>medicaments-exploration</code> :",
        styles['BodyJustify']
    ))

    # Benchmark Table
    bench_data = [
        [
            Paragraph("<b>Algorithme</b>", styles['TableHeader']),
            Paragraph("<b>Famille</b>", styles['TableHeader']),
            Paragraph("<b>F1-Score</b>", styles['TableHeader']),
            Paragraph("<b>Précision</b>", styles['TableHeader']),
            Paragraph("<b>Rappel</b>", styles['TableHeader']),
            Paragraph("<b>Durée</b>", styles['TableHeader']),
            Paragraph("<b>Mise à l'échelle</b>", styles['TableHeader']),
        ],
        [
            Paragraph("<b>HistGradientBoosting</b>", styles['TableCellBold']),
            Paragraph("Boosting (histogrammes)", styles['TableCell']),
            Paragraph("<b>0.8285</b>", styles['TableCellCenter']),
            Paragraph("0.8117", styles['TableCellCenter']),
            Paragraph("0.8460", styles['TableCellCenter']),
            Paragraph("<b>0.603 s</b>", styles['TableCellCenter']),
            Paragraph("Non requise", styles['TableCellCenter']),
        ],
        [
            Paragraph("GradientBoosting", styles['TableCell']),
            Paragraph("Boosting standard", styles['TableCell']),
            Paragraph("0.8243", styles['TableCellCenter']),
            Paragraph("0.8140", styles['TableCellCenter']),
            Paragraph("0.8347", styles['TableCellCenter']),
            Paragraph("2.502 s", styles['TableCellCenter']),
            Paragraph("Non requise", styles['TableCellCenter']),
        ],
        [
            Paragraph("DecisionTree (depth=6)", styles['TableCell']),
            Paragraph("Arbre de décision", styles['TableCell']),
            Paragraph("0.7895", styles['TableCellCenter']),
            Paragraph("0.7719", styles['TableCellCenter']),
            Paragraph("0.8079", styles['TableCellCenter']),
            Paragraph("0.022 s", styles['TableCellCenter']),
            Paragraph("Non requise", styles['TableCellCenter']),
        ],
        [
            Paragraph("KNN-7 (k=7)", styles['TableCell']),
            Paragraph("Plus proches voisins", styles['TableCell']),
            Paragraph("0.7123", styles['TableCellCenter']),
            Paragraph("0.6782", styles['TableCellCenter']),
            Paragraph("0.7500", styles['TableCellCenter']),
            Paragraph("0.015 s", styles['TableCellCenter']),
            Paragraph("Oui (StandardScaler)", styles['TableCellCenter']),
        ],
        [
            Paragraph("Régression Logistique", styles['TableCell']),
            Paragraph("Modèle linéaire", styles['TableCell']),
            Paragraph("0.6646", styles['TableCellCenter']),
            Paragraph("0.7338", styles['TableCellCenter']),
            Paragraph("0.6073", styles['TableCellCenter']),
            Paragraph("0.102 s", styles['TableCellCenter']),
            Paragraph("Oui (StandardScaler)", styles['TableCellCenter']),
        ],
        [
            Paragraph("Gaussian Naïve Bayes", styles['TableCell']),
            Paragraph("Bayésien probabiliste", styles['TableCell']),
            Paragraph("0.6550", styles['TableCellCenter']),
            Paragraph("0.4925", styles['TableCellCenter']),
            Paragraph("0.9774", styles['TableCellCenter']),
            Paragraph("0.005 s", styles['TableCellCenter']),
            Paragraph("Non requise", styles['TableCellCenter']),
        ]
    ]
    bench_table = Table(bench_data, colWidths=[115, 110, 52, 52, 52, 50, 80])
    bench_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 0.7, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.35, BORDER_COL),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('BACKGROUND', (0,1), (-1,1), SUCCESS_BG),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(bench_table)
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Décision d'ingénierie :</b> <code>HistGradientBoostingClassifier</code> est retenu. Il surpasse tous les modèles avec un F1 de <b>0,8285</b> (seuil requis: 0,75), tout en étant <b>4 fois plus rapide</b> que le Gradient Boosting standard grâce au binning par histogrammes.",
        styles['BodyJustify']
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph("3. Pipeline Modulaire Reproductible & Porte Qualité CI/CD (Phase C - TP 2)", styles['SectionH2']))
    phase_c_bullets = [
        "<b>Architecture modulaire :</b> <code>src/preparer.py</code> produit les données propres (train.csv/test.csv) ; <code>src/entrainer.py</code> entraîne le modèle selon <code>params.yaml</code> et génère <code>models/model.pkl</code> ; <code>src/evaluer.py</code> calcule les métriques dans <code>reports/metrics.json</code> et génère <code>reports/confusion.png</code>.",
        "<b>Zéro constante en dur :</b> Tout est piloté depuis <code>params.yaml</code> (taille test 0.25, random_state 42, algorithme, seuil_f1: 0.75).",
        "<b>Runs imbriqués MLflow :</b> Le run parent encapsule 3 runs enfants (<code>nested=True</code>), traçant précisément chaque étape.",
        "<b>Porte qualité bloquante :</b> Si F1 ≥ 0,75 ➔ tag <code>statut: accepte</code> et enregistrement au Model Registry. Si F1 < 0,75 ➔ tag <code>statut: refuse</code>, statut <code>FAILED</code> et interruption brutale par <code>sys.exit(1)</code> pour empêcher tout déploiement CI/CD dégradé.",
        "<b>Validation du refus & MLproject :</b> Testé avec la régression logistique (F1=0.66 ➔ arrêt bloquant). Validation nominale avec HistGradientBoosting (F1=0.823). Reproductibilité assurée par <code>mlflow run . --experiment-name medicaments-pipeline --env-manager=local</code>."
    ]
    for b in phase_c_bullets:
        story.append(Paragraph(f"• {b}", styles['BulletCustom']))
    story.append(Spacer(1, 4))

    story.append(Paragraph("4. Gouvernance, Registre, Alias, Sécurité & Service HTTP (Phase D - TP 3)", styles['SectionH2']))
    phase_d_bullets = [
        "<b>Signature formelle & Typage strict :</b> 11 features <code>double</code> (float64) et sortie <code>long</code> (int64) avec exemple d'entrée de 2 lignes.",
        "<b>Model Registry & Alias modernes :</b> 3 versions enregistrées dans <code>medicament-generique</code>. Configuration des alias <code>@production</code> (sur V1) et <code>@staging</code> (sur V3), remplaçant les anciens stages dépréciés.",
        "<b>Rollback instantané démontré :</b> Promotion de la V3 en production puis retour arrière vers la V1 via simple réassignation de l'alias dans SQLite, sans toucher à une seule ligne du code applicatif client.",
        "<b>Déploiement HTTP & Sécurité :</b> Inférence locale sur port 8000 via <code>mlflow models serve -m models:/medicament-generique@production -p 8000 --no-conda</code>. Requête valide ➔ HTTP 200 OK (<code>[1, 0]</code>) ; Requête altérée (texte au lieu de float) ➔ rejet immédiat HTTP 400 Bad Request.",
        "<b>Résolution de la sécurité Skops (MLflow 3.16+) :</b> Contournement de <code>UntrustedTypesFoundException</code> en déclarant la liste blanche <code>skops_trusted_types</code> pour autoriser les arbres scikit-learn en toute sécurité."
    ]
    for b in phase_d_bullets:
        story.append(Paragraph(f"• {b}", styles['BulletCustom']))
    story.append(Spacer(1, 4))

    # Bonus Challenges Box
    bonus_box_text = [
        "<b>• Défi 1 (Impact de la variable DCI) :</b> Gain mesuré sur tous les algorithmes : +3,35 % sur Régression Logistique, +11,37 % sur Arbre de Décision, et <b>+14,72 % sur HistGradientBoosting</b> (qui passe de 0,7222 à 0,8285).",
        "<b>• Défi 2 (Découpage honnête sans fuite de molécule) :</b> Évaluation avec <code>GroupShuffleSplit(groups=DCI1)</code> : le F1 chute de 0,8285 à <b>0,7015</b> (-0,127), quantifiant avec précision l'effet de fuite d'information causé par les multiples boîtages d'un même médicament.",
        "<b>• Défi 3 (NLP sur les formes galéniques) :</b> Extraction de variables textuelles (comprimé, injectable, sirop, longueur de désignation) : le F1 passe à <b>0,8453</b> (+0,0168 supplémentaire).",
        "<b>• Défi 4 (Paramétrage dynamique en CLI) :</b> Déclaration de paramètres dans <code>MLproject</code> permettant l'exécution personnalisée : <code>mlflow run . -P algorithme=hist_gradient_boosting --env-manager=local</code>."
    ]
    story.append(make_callout("SYNTHÈSE DES 4 DÉFIS BONUS ACCOMPLIS (+2 POINTS AU BARÈME)", bonus_box_text, bg_color=SUCCESS_BG, border_color=colors.HexColor("#A7F3D0"), title_color=SUCCESS, icon="🏆"))

    # ==================================================================
    # PAGE 3 : PARTIE II - QUESTIONS DE RÉFLEXION (Q1, Q2, Q3)
    # ==================================================================
    story.append(PageBreak())
    story.extend(part_banner("II", "Questions de Réflexion Susceptibles d'Être Posées par le Professeur"))

    story.append(Paragraph("A. Les 6 Questions Officielles du Sujet de TP (Attendues au Mot Près)", styles['SectionH2']))

    # Q1
    q1_pts = [
        "<b>Nature du modèle linéaire :</b> La régression logistique modélise le log-odds comme une combinaison linéaire directe des entrées (<code>log(p/(1-p)) = β^T X</code>). Elle impose une relation monotone et additive stricte.",
        "<b>Réalité pharmaceutique non-linéaire :</b> La classification princeps/générique dépend de <i>seuils réglementaires discontinus</i> et d'<i>interactions croisées</i> (ex. Si PPV > seuil ET taux = 70% ET nombre de génériques DCI > 3 alors Générique).",
        "<b>Avantage structurel des arbres :</b> Les modèles à base d'arbres (HistGradientBoosting, DecisionTree) découpent naturellement l'espace par partitions orthogonales en escalier, capturant ces règles réglementaires complexes sans transformation préalable."
    ]
    q1_tip = "« Les règles de prix pharmaceutiques sont des fonctions en escalier non linéaires que les arbres partitionnent nativement, tandis que la régression logistique est bridée par son hyperplan linéaire. »"
    story.append(make_qa("1", "OFFICIEL", "Pourquoi la régression logistique échoue-t-elle ici alors que les méthodes à base d'arbres réussissent ?", q1_pts, q1_tip))
    story.append(Spacer(1, 6))

    # Q2
    q2_pts = [
        "<b>Situation pour un médicament entièrement nouveau :</b> Si une molécule (DCI) totalement nouvelle arrive sur le marché marocain, elle n'a aucune occurrence préalable dans la base. Son compte initial <code>nb_presentations_dci</code> vaut donc <b>1</b>.",
        "<b>Implication sur la prédiction :</b> Le modèle prédira avec certitude qu'il s'agit d'un <b>Princeps (classe 0)</b>. Métierement, cette décision est parfaitement exacte : toute nouvelle molécule introduite est protégée par un brevet initial.",
        "<b>Risque en production (Effet de latence) :</b> Le jour où le brevet expire et que le premier générique arrive sur le marché, son compte DCI initial sera encore très faible (1 ou 2). Le modèle risque de le sous-classer en princeps tant que le référentiel n'est pas enrichi dynamiquement."
    ]
    q2_tip = "« Décision exacte pour une nouvelle molécule (toujours un princeps sous brevet), mais risque de classer à tort le tout premier générique tant que la base n'a pas intégré les concurrents. »"
    story.append(make_qa("2", "OFFICIEL", "Votre meilleure variable construite utilise-t-elle une information disponible pour un médicament nouveau ? Implications ?", q2_pts, q2_tip))
    story.append(Spacer(1, 6))

    # Q3
    q3_pts = [
        "<b>Origine du risque (Conditionnements multiples) :</b> Un même médicament est présent sous plusieurs conditionnements (boîte de 14 et 28 comprimés, dosage 500mg et 1000mg) partageant le même nom et la même DCI mais ayant des codes-barres distincts.",
        "<b>Fuite d'information (Data Leakage) :</b> Un découpage purement aléatoire (<code>train_test_split</code>) place une boîte dans le train et l'autre dans le test. Le modèle apprend par cœur les propriétés du médicament et les retrouve en test : les métriques sont artificiellement sur-évaluées.",
        "<b>Mesure rigoureuse (Défi Bonus 2) :</b> En réalisant un découpage par groupes avec <code>GroupShuffleSplit(groups=DCI1)</code>, le F1 passe de <b>0,8285</b> à <b>0,7015</b>, quantifiant exactement la fuite d'information à <b>-0,127 en score F1</b>."
    ]
    q3_tip = "« Avec GroupShuffleSplit, le F1 chute de 83% à 70%, prouvant que le split aléatoire triche en mémorisant des boîtages quasi-identiques de la même marque. »"
    story.append(make_qa("3", "OFFICIEL", "Le fichier contient des lignes quasi-identiques. Quel risque pour le découpage aléatoire et comment le mesurer ?", q3_pts, q3_tip))

    # ==================================================================
    # PAGE 4 : SUITE PARTIE II - QUESTIONS OFFICIELLES (Q4, Q5, Q6)
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("A. Les 6 Questions Officielles du Sujet de TP (Suite)", styles['SectionH2']))

    # Q4
    q4_pts = [
        "<b>Interprétation par l'orchestrateur CI/CD :</b> Dans une chaîne d'automatisation (GitHub Actions, GitLab CI, Jenkins), le succès d'un job repose uniquement sur le code de retour du processus (exit code). Le code <code>0</code> signifie le succès absolu.",
        "<b>Conséquence catastrophique d'un code 0 :</b> Bien que tagué 'refuse' dans MLflow, l'outil CI/CD aurait enchaîné les étapes suivantes : conteneurisation Docker, promotion automatique et mise en production d'un modèle médiocre (régression silencieuse).",
        "<b>Garantie de sécurité :</b> L'utilisation de <code>sys.exit(1)</code> (code non nul) est le seul mécanisme bloquant capable de stopper net le pipeline CI/CD et de lever une alerte opérationnelle."
    ]
    q4_tip = "« Un code de sortie 0 aurait trompé la CI/CD en lui faisant croire au succès, déployant silencieusement un modèle dégradé en production. Lever sys.exit(1) est obligatoire. »"
    story.append(make_qa("4", "OFFICIEL", "Que se serait-il passé dans une chaîne automatisée si le pipeline refusé s'était terminé avec le code 0 ?", q4_pts, q4_tip))
    story.append(Spacer(1, 6))

    # Q5
    q5_pts = [
        "<b>Ce qui a changé côté serveur (MLflow Tracking / Registry) :</b> Dans la base de données SQLite du registre, le pointeur de métadonnées de l'alias <code>@production</code> a été réassigné de la Version 3 vers la Version 1.",
        "<b>Ce qui n'a PAS changé côté application cliente :</b> Le code applicatif reste strictement identique (<code>client.get_model_version_by_alias('medicament-generique', 'production')</code> ou requêtes HTTP sur l'URL <code>/invocations</code>).",
        "<b>Bénéfice opérationnel :</b> Découplage total entre le code client et la version physique du modèle. Rollback instantané sans redéploiement de code ni indisponibilité de service (Zero-Downtime)."
    ]
    q5_tip = "« Côté serveur : le pointeur d'alias SQLite a basculé de V3 à V1. Côté client : aucune ligne de code ni URL n'a bougé, l'application continue d'appeler l'alias sans interruption. »"
    story.append(make_qa("5", "OFFICIEL", "Lors du rollback, qu'est-ce qui a changé côté serveur et qu'est-ce qui n'a pas changé côté application ?", q5_pts, q5_tip))
    story.append(Spacer(1, 6))

    # Q6
    q6_pts = [
        "<b>Cause 1 - Réformes des prix et inflation (Data Drift / Covariate Shift) :</b> Le décret marocain n° 2-13-852 a imposé des révisions drastiques à la baisse des prix publics et des marges de distribution. La distribution de <code>PPV</code>, <code>PH</code> et <code>PRIX_BR</code> a fortement changé depuis 2014.",
        "<b>Cause 2 - Expirations massives de brevets (Concept Drift) :</b> Entre 2014 et 2026, des dizaines de molécules princeps sont tombées dans le domaine public. Les DCI qui avaient <code>nb_presentations_dci = 1</code> en ont désormais 10 ou 20, modifiant la relation statistique avec la cible.",
        "<b>Moyens de détection en production :</b> 1) Tests statistiques de dérive (test de Kolmogorov-Smirnov sur les features numériques continues ou Population Stability Index via Evidently AI) ; 2) Suivi temporel continu du F1 sur les nouveaux médicaments étiquetés chaque mois."
    ]
    q6_tip = "« Distinguer Data Drift (baisse des prix par décret) et Concept Drift (expiration des brevets modifiant la concurrence DCI), détectables par test de Kolmogorov-Smirnov et suivi mensuel du F1. »"
    story.append(make_qa("6", "OFFICIEL", "Données de 2014 : citez deux causes concrètes de dégradation aujourd'hui et vos moyens de détection.", q6_pts, q6_tip))

    # ==================================================================
    # PAGE 5 : QUESTIONS D'ARCHITECTURE MLOPS (Q7, Q8, Q9, Q10)
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("B. Questions d'Architecture MLOps & Bonnes Pratiques d'Ingénierie", styles['SectionH2']))

    # Q7
    q7_pts = [
        "<b>Rigidité des Stages dépréciés :</b> Les anciens stages (None, Staging, Production, Archived) étaient rigides, limités à un vocabulaire figé, et imposaient une relation un-à-un ne convenant pas aux architectures modernes.",
        "<b>Avantages des Alias :</b> Introduits dans MLflow 2.8+, les Alias sont des étiquettes mutables arbitraires (ex. <code>@champion</code>, <code>@challenger</code>, <code>@production-casablanca</code>). Ils permettent de gérer le canary deployment, l'A/B testing et le shadow traffic.",
        "<b>Pérennité logicielle :</b> Les stages sont officiellement marqués dépréciés par MLflow et seront retirés dans les prochaines versions."
    ]
    q7_tip = "« Les stages sont dépréciés depuis MLflow 2.8. Les alias offrent une souplesse totale pour gérer des topologies de déploiement modernes (A/B testing, Canary, Shadow). »"
    story.append(make_qa("7", "ARCHITECTURE", "Pourquoi avoir utilisé les Alias MLflow plutôt que les traditionnels Stages (Staging, Production) ?", q7_pts, q7_tip))
    story.append(Spacer(1, 5))

    # Q8
    q8_pts = [
        "<b>Discrétisation par histogrammes :</b> <code>HistGradientBoosting</code> regroupe les variables continues en 256 bacs (bins), réduisant la complexité de calcul des coupures d'arbre de O(N·log N) à O(N·bins).",
        "<b>Performances constatées :</b> Temps d'apprentissage de <b>0,60 s</b> contre <b>2,50 s</b> pour le Gradient Boosting classique (4 fois plus rapide), avec un F1 supérieur (0,8285 vs 0,8243).",
        "<b>Gestion native des valeurs manquantes :</b> L'algorithme supporte nativement les NaN en leur affectant une branche dédiée lors de la construction des arbres.",
        "<b>Sans dépendance externe :</b> Fournit la rapidité de LightGBM directement au sein de scikit-learn standard sans dépendance binaire externe."
    ]
    q8_tip = "« Il discrétise les données en histogrammes de 256 bacs, ce qui divise le temps d'apprentissage par 4 tout en améliorant la précision, sans dépendance C++ externe. »"
    story.append(make_qa("8", "ALGORITHME", "Pourquoi HistGradientBoosting est-il si supérieur au Gradient Boosting standard sur ce cas d'usage ?", q8_pts, q8_tip))
    story.append(Spacer(1, 5))

    # Q9
    q9_pts = [
        "<b>Vulnérabilité critique de Pickle :</b> Le format standard <code>pickle</code> de Python permet l'exécution de code arbitraire à distance (RCE) lors de la désérialisation d'un fichier altéré.",
        "<b>Protection Skops :</b> Depuis MLflow 3.16, la bibliothèque <code>skops</code> sécurise le stockage des modèles en vérifiant que chaque type sérialisé figure dans une liste blanche audité.",
        "<b>Résolution :</b> Les prédicteurs C internes des arbres scikit-learn étant bloqués par sécurité, l'argument <code>skops_trusted_types=['sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor', 'sklearn.tree._tree.Tree']</code> rétablit la compatibilité sans compromettre la sécurité."
    ]
    q9_tip = "« Pickle permet d'injecter du code malveillant. Skops inspecte le fichier et n'autorise que notre liste blanche explicite d'arbres scikit-learn. »"
    story.append(make_qa("9", "SÉCURITÉ", "Qu'est-ce que l'exception UntrustedTypesFoundException (skops) et quel est le risque avec pickle ?", q9_pts, q9_tip))
    story.append(Spacer(1, 5))

    # Q10
    q10_pts = [
        "<b>Définition :</b> Le <i>Train-Serving Skew</i> est la divergence entre le traitement appliqué aux données d'entraînement et celui appliqué aux requêtes en production. C'est une cause majeure d'échec silencieux en IA.",
        "<b>Solution mise en place :</b> Centralisation stricte de toute la logique de transformation dans la fonction unique <code>transformer_donnees()</code> du module <code>src/preparer_donnees.py</code>.",
        "<b>Garantie par la Signature MLflow :</b> Elle force la validation stricte des noms de colonnes et des types (double/float64) dès la réception de la requête HTTP, rejetant immédiatement toute anomalie."
    ]
    q10_tip = "« Une fonction de prétraitement unique partagée et un schéma de signature MLflow strict garantissent une parité parfaite entre entraînement et production. »"
    story.append(make_qa("10", "DATA INTEGRITY", "Qu'est-ce que le Train-Serving Skew et comment notre architecture le prévient-elle ?", q10_pts, q10_tip))

    # ==================================================================
    # PAGE 6 : QUESTIONS DE DÉPLOIEMENT, CYCLE DE VIE & PRODUCTION (Q11, Q12, Q13, Q14)
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("C. Questions sur le Déploiement, la Haute Disponibilité & le Cycle de Vie", styles['SectionH2']))

    # Q11
    q11_pts = [
        "<b>Shadow Deployment (Déploiement fantôme) :</b> Le nouveau modèle reçoit une copie miroir du trafic réel sans renvoyer ses prédictions aux clients. On vérifie sa latence, sa consommation mémoire et ses résultats sans aucun impact utilisateur.",
        "<b>Canary Deployment (Déploiement canari) :</b> On achemine progressivement 5 % puis 25 % puis 100 % du trafic vers la nouvelle version via un ingress/load balancer, en surveillant les taux d'erreur HTTP 500 et la latence médiane.",
        "<b>Bascule atomique via Alias :</b> Le passage de l'alias <code>@production</code> à la nouvelle version s'effectue en quelques millisecondes dans le registre, sans interruption de service."
    ]
    q11_tip = "« Shadow Deployment pour observer le modèle sans risque, suivi d'un Canary Deployment progressif pour basculer le trafic en douceur sans interruption. »"
    story.append(make_qa("11", "DÉPLOIEMENT", "Comment déployer une nouvelle version en production sans rupture de service et sans risque d'incident ?", q11_pts, q11_tip))
    story.append(Spacer(1, 5))

    # Q12
    q12_pts = [
        "<b>Limite de l'Accuracy :</b> L'accuracy traite les faux positifs et les faux négatifs de manière indifférenciée et peut masquer de graves faiblesses sur des sous-populations sensibles.",
        "<b>Supériorité du F1-Score :</b> En tant que moyenne harmonique entre précision et rappel (F1 = 2·P·R / (P+R)), le F1 pénalise sévèrement un modèle déséquilibré qui sacrifierait le rappel pour doper sa précision.",
        "<b>Impact métier pharmaceutique :</b> Prédire un princeps en générique fausse les calculs de remboursement public ; prédire un générique en princeps pénalise le budget du citoyen. Les deux erreurs ont un impact économique direct symétrique."
    ]
    q12_tip = "« Le F1-score est la moyenne harmonique de la précision et du rappel ; il garantit que le modèle équilibre parfaitement détection et exactitude. »"
    story.append(make_qa("12", "MÉTRIQUES", "Pourquoi avoir choisi le F1-Score plutôt que l'Accuracy ou la ROC-AUC comme critère de validation ?", q12_pts, q12_tip))
    story.append(Spacer(1, 5))

    # Q13
    q13_pts = [
        "<b>Pattern Champion-Challenger :</b> Tout nouveau modèle réentraîné (Challenger) ne doit pas seulement dépasser un seuil absolu (0,75), il doit obligatoirement battre les performances du modèle en production (Champion) sur un <i>golden test set</i> verrouillé.",
        "<b>Tests de non-régression comportementaux :</b> Vérification de scénarios limites critiques (ex. médicaments anticancéreux vitaux à 30 000 DH) pour s'assurer que leurs décisions ne sont pas corrompues.",
        "<b>Déploiement en deux temps :</b> Le nouveau modèle est affecté à l'alias <code>@staging</code> pour validation technique avant toute promotion en <code>@production</code>."
    ]
    q13_tip = "« Pattern Champion-Challenger sur un jeu de test de référence verrouillé, doublé de tests de non-régression sur des cas limites métier. »"
    story.append(make_qa("13", "CONTINUOUS TRAINING", "Comment organiser un réentraînement continu (Continuous Training - CT) sans régression silencieuse ?", q13_pts, q13_tip))
    story.append(Spacer(1, 5))

    # Q14
    q14_pts = [
        "<b>DVC gère les données volumineuses et le graphe de calcul (DAG) :</b> Il versionne les gros fichiers (données brutes Excel, artefacts modèles) hors de Git via des pointeurs <code>.dvc</code>, et gère le cache pour éviter les recalculs inutiles.",
        "<b>MLflow gère l'expérimentation, les métriques et le service :</b> Il enregistre les hyperparamètres, les courbes d'apprentissage, gère le Model Registry avec ses alias et expose l'API REST de serving.",
        "<b>Complémentarité parfaite :</b> DVC assure la reproductibilité physique des données et des pipelines ; MLflow assure la gouvernance, l'observabilité et le déploiement opérationnel."
    ]
    q14_tip = "« DVC gère le versionnement des données volumineuses et le cache du pipeline ; MLflow trace les métriques, gère le registre de versions et sert l'API HTTP. »"
    story.append(make_qa("14", "DVC VS MLFLOW", "Quelle est l'articulation exacte entre DVC et MLflow dans une infrastructure MLOps professionnelle ?", q14_pts, q14_tip))

    # ==================================================================
    # PAGE 7 : QUESTIONS PIÈGES DU PROFESSEUR (Q15, Q16, Q17)
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("D. Les Questions Pièges Classiques de l'Examinateur à l'Oral", styles['SectionH2']))

    # Q15
    q15_pts = [
        "<b>Ce qui se passe :</b> Le serveur d'inférence HTTP MLflow attend en entrée les 11 colonnes numériques de la signature (<code>ppv</code>, <code>prix_br</code>, <code>nb_presentations_dci</code>, etc.). Il ne reçoit pas directement la chaîne de texte de la DCI.",
        "<b>Rôle du Middleware / API Gateway :</b> C'est le service applicatif en amont qui transforme les caractéristiques textuelles en variables numériques. Si la DCI est inconnue, le middleware calcule <code>nb_presentations_dci = 1</code>, et le modèle renvoie la prédiction <b>0 (Princeps)</b> sans aucune erreur technique.",
        "<b>Code HTTP :</b> Le serveur renvoie un code HTTP 200 OK car le contrat de signature (11 variables numériques de type double) est parfaitement honoré."
    ]
    q15_tip = "« Le serveur HTTP ne reçoit que des features numériques selon sa signature ; si la DCI est nouvelle, le middleware calcule nb_presentations_dci = 1 et le modèle prédit Princeps sans planter. »"
    story.append(make_qa("15", "PIÈGE ORAL", "Si le client envoie une nouvelle DCI inconnue à votre API HTTP, que se passe-t-il exactement ?", q15_pts, q15_tip))
    story.append(Spacer(1, 6))

    # Q16
    q16_pts = [
        "<b>Le piège de l'examinateur :</b> « Votre script <code>preparer.py</code> calcule <code>nb_presentations_dci</code> sur l'ensemble de la table avant de faire le découpage train/test : n'avez-vous pas introduit une fuite d'information (Data Leakage) ? »",
        "<b>La réponse d'expert :</b> « Oui, d'un point de vue strict, calculer la fréquence sur tout le jeu avant le split injecte une fuite de fréquence globale du test vers le train. »",
        "<b>La correction industrielle :</b> « Pour une rigueur absolue en production, on calcule la table des fréquences de DCI exclusivement sur le jeu d'entraînement, on la persiste dans un Feature Store, et lors du prétraitement du test ou de la production, on applique un <code>map</code> avec imputation par défaut à 1 pour toute DCI inédite. »"
    ]
    q16_tip = "« Reconnaitre la fuite de fréquence et proposer la solution industrielle : calculer les fréquences sur le train seul et imputer 1 par défaut pour toute DCI inconnue. (Effet garanti sur le jury !) »"
    story.append(make_qa("16", "PIÈGE EXPERT", "Votre script preparer.py calcule nb_presentations_dci avant le split train/test : y a-t-il Data Leakage ?", q16_pts, q16_tip))
    story.append(Spacer(1, 6))

    # Q17
    q17_pts = [
        "<b>Comportement par défaut de MLflow :</b> Par défaut, la commande <code>mlflow models serve</code> tente de créer un environnement isolé Conda en analysant le fichier <code>conda.yaml</code> lors du déploiement.",
        "<b>Spécificité de Windows :</b> L'initialisation de sous-shells Conda sous Windows génère fréquemment des conflits de chemins, des lenteurs ou des blocages liés aux politiques d'exécution de scripts PowerShell.",
        "<b>Rôle du drapeau <code>--no-conda</code> :</b> Il ordonne à MLflow d'utiliser directement l'interpréteur Python actif de l'environnement virtuel courant (<code>.venv</code>), assurant un lancement instantané, fiable et sans dépendance externe."
    ]
    q17_tip = "« --no-conda force l'utilisation immédiate du .venv courant sans tenter d'initialiser un environnement Conda lourd et source de blocages de scripts sous Windows. »"
    story.append(make_qa("17", "WINDOWS / SYSTÈME", "Pourquoi la commande mlflow models serve a-t-elle besoin de l'option --no-conda sous Windows ?", q17_pts, q17_tip))

    # ==================================================================
    # PAGE 8 : PARTIE III - FICHE MÉMO & CHECKLIST DE SOUTENANCE
    # ==================================================================
    story.append(PageBreak())
    story.extend(part_banner("III", "Fiche Mémo & Checklist Finale pour la Soutenance"))

    story.append(Paragraph("1. Le Glossaire MLOps Indispensable pour l'Oral", styles['SectionH2']))

    glossary_data = [
        [
            Paragraph("<b>Concept MLOps</b>", styles['TableHeader']),
            Paragraph("<b>Définition & Application Pratique dans notre Projet</b>", styles['TableHeader'])
        ],
        [
            Paragraph("<b>Run imbriqué (Nested Run)</b>", styles['TableCellBold']),
            Paragraph("Hiérarchie MLflow où un run parent (pipeline complet) englobe plusieurs sous-runs enfants (préparer, entraîner, évaluer).", styles['TableCell'])
        ],
        [
            Paragraph("<b>Model Registry</b>", styles['TableCellBold']),
            Paragraph("Répertoire centralisé et versionné hébergeant les modèles validés, avec métadonnées, historiques et gestion des cycles de vie.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Alias</b>", styles['TableCellBold']),
            Paragraph("Étiquette mutable (ex. <code>@production</code>) pointant vers une version physique spécifique sans changer l'URL appelée par les clients.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Signature de Modèle</b>", styles['TableCellBold']),
            Paragraph("Contrat formel strict définissant les entrées (11 doubles) et sorties (1 long), rejetant en amont toute requête HTTP non conforme (400 Bad Request).", styles['TableCell'])
        ],
        [
            Paragraph("<b>Data Leakage</b>", styles['TableCellBold']),
            Paragraph("Contamination du train par le test (ex. conditionnements multiples d'une même marque), mesurée à -0,127 F1 via GroupShuffleSplit.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Data Drift vs Concept Drift</b>", styles['TableCellBold']),
            Paragraph("Data Drift : dérive de distribution des entrées (ex. réformes de prix). Concept Drift : changement de la relation entrée-cible (ex. brevets expirés).", styles['TableCell'])
        ],
        [
            Paragraph("<b>Train-Serving Skew</b>", styles['TableCellBold']),
            Paragraph("Divergence de traitement entre l'entraînement et l'inférence temps réel, évitée par une fonction unique <code>transformer_donnees()</code>.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Skops</b>", styles['TableCellBold']),
            Paragraph("Sérialisation sécurisée remplaçant pickle dans MLflow pour empêcher l'exécution de code malveillant à distance (RCE).", styles['TableCell'])
        ]
    ]
    glossary_table = Table(glossary_data, colWidths=[155, 356])
    glossary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 0.7, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.35, BORDER_COL),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(glossary_table)
    story.append(Spacer(1, 4))

    story.append(Paragraph("2. Les 4 Commandes de Démonstration en Direct pour l'Examinateur", styles['SectionH2']))
    cmd_data = [
        [
            Paragraph("<b>Étape</b>", styles['TableHeader']),
            Paragraph("<b>Commande PowerShell</b>", styles['TableHeader']),
            Paragraph("<b>Résultat Immédiat</b>", styles['TableHeader'])
        ],
        [
            Paragraph("<b>1. Serveur MLflow</b>", styles['TableCellBold']),
            Paragraph("<code>mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts --host 127.0.0.1 --port 5000</code>", styles['CodeText']),
            Paragraph("Démarre le serveur et le registre sur <code>http://127.0.0.1:5000</code>.", styles['TableCell'])
        ],
        [
            Paragraph("<b>2. Pipeline Complet</b>", styles['TableCellBold']),
            Paragraph("<code>$env:MLFLOW_TRACKING_URI=\"http://127.0.0.1:5000\"; python pipeline.py</code>", styles['CodeText']),
            Paragraph("Exécute les 3 étapes, vérifie le seuil F1 ≥ 0,75 et enregistre la V1.", styles['TableCell'])
        ],
        [
            Paragraph("<b>3. Serveur Inférence</b>", styles['TableCellBold']),
            Paragraph("<code>mlflow models serve -m \"models:/medicament-generique@production\" -p 8000 --no-conda</code>", styles['CodeText']),
            Paragraph("Expose le microservice de prédiction sur le port 8000.", styles['TableCell'])
        ],
        [
            Paragraph("<b>4. Test Inférence HTTP</b>", styles['TableCellBold']),
            Paragraph("<code>python src/test_service_http.py</code>", styles['CodeText']),
            Paragraph("Envoie payload valide (➔ 200 OK) et payload altéré (➔ 400 Bad Request).", styles['TableCell'])
        ]
    ]
    cmd_table = Table(cmd_data, colWidths=[95, 256, 160])
    cmd_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('BOX', (0,0), (-1,-1), 0.7, BORDER_COL),
        ('INNERGRID', (0,0), (-1,-1), 0.35, BORDER_COL),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(cmd_table)
    story.append(Spacer(1, 4))

    story.append(Paragraph("3. Les 5 Règles d'Or pour Réussir votre Soutenance Orale", styles['SectionH2']))
    tips_box_text = [
        "<b>1. Montrer l'Interface MLflow en direct :</b> Ouvrez <code>http://127.0.0.1:5000</code>. Montrez la hiérarchie du run parent avec ses 3 runs enfants, la matrice de confusion, et le Model Registry avec l'alias <code>@production</code>.",
        "<b>2. Insister sur la Porte Qualité bloquante :</b> Expliquez comment vous avez simulé le refus avec la régression logistique et pourquoi l'arrêt par <code>sys.exit(1)</code> protège la CI/CD contre les régressions silencieuses.",
        "<b>3. Mettre en avant le Feature Engineering :</b> Présentez la variable <code>nb_presentations_dci</code> (+14,7% de F1) et sa justification métier (la concurrence post-brevet). Les jurys valorisent les intuitions métiers solides.",
        "<b>4. Démontrer la Sécurité par Signature :</b> Rappelez que le serveur HTTP rejette automatiquement en 400 Bad Request les payloads incohérents, garantissant qu'aucune anomalie ne corrompra le modèle en production.",
        "<b>5. Mentionner le Défi 2 (GroupShuffleSplit) :</b> Prouver que vous comprenez la fuite d'information et que vous l'avez mesurée à -0,127 de F1 témoigne d'une véritable maturité d'ingénieur senior."
    ]
    story.append(make_callout("CONSEILS DE SOUTENANCE DU DATA SCIENTIST", tips_box_text, bg_color=WARNING_BG, border_color=colors.HexColor("#FDE68A"), title_color=colors.HexColor("#92400E"), icon="⭐"))

    # Build the PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Document PDF généré avec succès : {pdf_filename}")

    # Copy to tp_synthese as well
    dest_path = os.path.join("tp_synthese", pdf_filename)
    shutil.copyfile(pdf_filename, dest_path)
    print(f"Copie enregistrée dans : {dest_path}")

if __name__ == "__main__":
    build_pdf()
