# CampusMind AI — Phase 2 Independent University Research Workbook Audit Report

**Audit Date:** December 27, 2026  
**Original Backup:** [CampusMind_University_Research_BACKUP_Phase1.xlsx](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/research/CampusMind_University_Research_BACKUP_Phase1.xlsx)  
**Audited Workbook:** [CampusMind_University_Research.xlsx](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/research/CampusMind_University_Research.xlsx)  
**Application Code Status:** Unmodified (only files inside `research/` were created/updated)

> [!IMPORTANT]
> All university rankings in this workbook are **evidence-based comparative assessments** computed from the seven user-defined criteria and weights (`10/20/20/15/10/15/10`). They are **not** official rankings.

---

## 1. Executive Summary of Audit Improvements

| Audit Dimension | Phase 1 Baseline | Phase 2 Audited | Impact |
| :--- | :---: | :---: | :--- |
| **Tuition Escalation Accuracy** | Flat `Year-1 × 4` on BITS, Amity, Thapar; 2026 cohort mixed into BIT Mesra & MUJ | **5 explicit fee models** (`11 FLAT`, `3 ESCALATING_EXACT`, `6 ESCALATING_ESTIMATED`, `4 TIERED`, `1 LOGIN_GATED`) + `Yr1–Yr4` schedule & one-time/mandatory fee column | Eliminated `×4` understatement on escalating schedules (e.g., BITS Pilani `₹22.00L → ₹23.71L`) |
| **Placement Comparability** | Derived ratio and self-reported `%` mixed in 1 column; missing `higher_studies` & outdated rows | Separate `Derived Placed/Graduating Ratio` (formula) vs. `Officially Reported Placement %`, dedicated `Higher Studies` & `Denominator Definition` columns, `Data Scope` tiers | Full cross-university comparability (`25` standardized NIRF 2025 AY 2023–24 rows + `1` historical + `22` portal/branch rows = `48`) |
| **Evaluation Evidence URLs** | `88/175` deep (`87` generic root homepages) | **`145/153` deep** (`8` subdomain roots; `22` honestly marked `Not Verified (No Deep URL)`) | Generic root links no longer masquerade as specific evidence |
| **Placement_Data URLs** | `28/47` deep (`19` generic) | **`46/46` deep (`0` generic)** | 100% deep PDF/portal coverage where links exist |
| **Fees_Data URLs** | `6/25` deep (`19` generic) | **`22/24` deep (`2` dedicated portal roots)** | Only `admissions.bits-pilani.ac.in` & `feeportal.sathyabama.ac.in` remain subdomain roots |
| **Sources Register** | `103` entries (`61` deep) | **`175` deduplicated entries (`169` deep, `0` redirects)** | +70% verified traceability |
| **Confidence Levels** | `17 High / 7 Medium / 1 Low` | **`14 High / 10 Medium / 1 Low`** (objective deep-link + conflict + governance rules) | Honest downgrades where fees are tiered/login-gated or conflicts exist |
| **Formula Errors (Excel COM)** | `0` | **`0`** across all 6 sheets | 100% verified with cached values saved |

---

## 2. Priority 1 — Tuition & Fee Model Audit Corrections

No `Year-1 × 4` formula is used anywhere an annual or semester escalation applies.

| ID | University | Phase 1 Tuition | Phase 2 Fee Model | Phase 2 Audited 4-Yr Tuition | Key Correction / Finding |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **U01** | BITS Pilani | ₹22,00,000 *(flat ×4)* | `ESCALATING_ESTIMATED` (`5.0%`) | **₹23,70,569** *(formula)* | Corrected ~5% annual escalation: ₹5.50L → ₹5.78L → ₹6.06L → ₹6.37L (+₹60.5k admission, ₹3k caution, summer term ₹96.3k). Note AY 2026–27 entry rose to ₹2.915L/sem. |
| **U06** | Thapar (TIET) | ₹20,56,000 *(flat ×4)* | `ESCALATING_ESTIMATED` | *(Blank — Web Kiosk gated)* | 2025–26 → 2026–27 entry tuition jumped +5.1% (₹2.445L → ₹2.57L/sem); continuing-student schedule is Web Kiosk-gated. Mandatory Dev+Other = ₹1.36L/yr. |
| **U11** | Amity Noida | ₹17,52,000 *(flat ×4)* | `ESCALATING_ESTIMATED` (`5.0%`) | **₹18,87,835** *(formula)* | Official guidelines apply ~5% annual tuition escalation; compounded Yr1–Yr4 formula applied. |
| **U12** | SASTRA | ₹7,32,721 | `ESCALATING_EXACT` (`5.0%`) | **₹7,32,721** *(formula)* | Verified exact 5% annual increase from ₹85,000/sem Yr 1. |
| **U13** | UPES | *(Blank)* | `ESCALATING_ESTIMATED` (`7.0%`) | *(Blank)* | Official SoAE table = ₹20.40L combined Tuition+ASF (~7%/yr); exact CSE (AI & ML) PDF (~₹20.95L–₹22.40L) not indexed verbatim. |
| **U14** | SIMATS (SSE) | ₹18,40,000 | `FLAT` *(w/ caveat)* | **₹8,40,000 tuition** (+₹10L lab) | Separated pure tuition (₹2.10L/yr) from mandatory lab fee (₹2.50L/yr) = ₹18.40L combined. Distinct from SEC (Anna Univ.). |
| **U15** | SIT Pune | ₹16,00,000 | `FLAT` *(w/ caveat)* | **₹16,00,000** | Official footnote allows up to 10% increase over program duration + govt taxes. |
| **U16** | LPU | ₹16,00,000 | `FLAT` (`0.0%`) | **₹12,80,000** | Standard B.Tech CSE (AI & ML) base is ₹1.60L/sem (₹12.80L/4yr); ₹14.4L–₹16.0L applies to Honours/GenAI tracks. |
| **U17** | BIT Mesra | ₹15,64,000 *(2026 PDF)* | `ESCALATING_EXACT` (`9.8%`) | **₹14,14,000** *(2025 PDF)* | Aligned to official AY 2025–26 batch PDF (₹1.53L/₹1.67L/₹1.845L/₹2.025L per sem); 2026–27 batch (₹15.64L) noted clearly. |
| **U18** | Graphic Era | ₹17,27,450 | `ESCALATING_ESTIMATED` (`5.0%`) | **₹17,27,450** *(formula)* | Yr2→Yr4 compounds at exact 5.0%; static public PDF not indexed. |
| **U19** | Manipal Jaipur | ₹19,48,000 *(2026–27)* | `FLAT` (`0.0%`) | **₹18,04,000** *(2025–26)* | Aligned to AY 2025–26 flat rate (₹4.51L/yr); AY 2026–27 rose +7.98% to ₹4.87L/yr. |
| **U20** | Sathyabama | *(Blank)* | `LOGIN_GATED` | *(Blank)* | Confirmed strictly login-gated on `feeportal.sathyabama.ac.in`. |
| **U21** | Christ Univ. | ₹13,80,000 | `ESCALATING_ESTIMATED` | *(Blank)* | Karnataka vs Other State differential confirmed; exact crawlable official AY 2025–26 table not indexed. |
| **U25** | Chitkara | ₹14,30,000 *(flat ×4)* | `ESCALATING_EXACT` (`7.5%`) | **₹14,30,000** *(exact steps)* | Corrected to exact semester step-up: ₹1.55L (Yr1) → ₹1.75L (Yr2) → ₹1.925L (Yr3–4), +₹50k ETS/CAS. |

Tiered models retained transparently: **VIT (`U03`)** Cat 1–5 (₹7.80L–₹19.60L/4yr, blank flat cell), **Amrita (`U05`)** Slabs 1–5 (₹6.0L–₹24.0L/4yr with **irreversible one-way CGPA slippage rule**, blank flat cell), **Vignan (`U22`)** Cat A ₹2.80L/yr (Cat B ₹3.80L/yr), **Vel Tech (`U24`)** locked base cap ₹2.90L/yr (+₹20k/yr mandatory non-tuition).

---

## 3. Priority 2 — Placement Comparability Audit Fixes

- **Separated Metrics:** `Derived Placed / Graduating Ratio` (Excel formula `Placed / Graduating in Minimum Stipulated Time`) is cleanly separated from `Officially Reported Placement %` (university-claimed, denominator often undisclosed).
- **SIMATS (`U14`, `IR-E-I-1441`):** Recovered actual **AY 2023–24** row (`1,269` grad, `786` placed = `61.9%`, `172` higher studies, **`₹4.72 LPA`** median); kept Phase 1's AY 2022–23 row (`349/1,260 = 27.7%`, `₹4.48 LPA`) labeled as historical cohort.
- **KIIT (`U10`, `IR-E-U-0356`):** Recovered missing `higher_studies = 81` (`3,547` grad, `1,236` placed = `34.8%`, `₹7.40 LPA` median) and flagged sharp YoY drop from AY 2022–23 (`72.8%`).
- **Sathyabama (`U20`, `IR-E-U-0474`):** Resolved conflicting third-party mirror (`2,927/3,122 = 93.8%`, `₹6.30 LPA`) in favor of official `IR-E-U-0474` AY 2023–24 (`1,502/2,801 = 53.6%`, `201` HS, **`₹6.00 LPA`** median).
- **Chitkara (`U25`, `IR-E-U-0373`):** Confirmed official `₹6.75 LPA` median (`598/1,999 = 29.9%`, `402` HS) vs conflicting secondary marketing mirrors (`₹8.75–₹9.85 LPA`).

---

## 4. Documented Score Changes (No Silent Edits)

Weights remained unchanged (`10/20/20/15/10/15/10`). Only **6 individual criterion scores** across 5 universities changed, each directly tied to newly verified Phase 2 evidence:

| ID | University | Criterion | Phase 1 → Phase 2 (Δ) | Evidence Reason |
| :---: | :--- | :--- | :---: | :--- |
| **U09** | KL University (KLEF) | Academic Reputation | `6.5 → 5.8` (**−0.7**) | Feb 2025 CBI NAAC bribery arrests & **5-year NAAC re-accreditation ban** |
| **U14** | SIMATS | Placements & Internships | `4.8 → 5.5` (**+0.7**) | Recovered AY 2023–24 NIRF row (`786/1,269 = 61.9%`, `₹4.72 LPA`) |
| **U14** | SIMATS | Affordability & Value | `4.0 → 4.3` (**+0.3**) | Higher verified median (`₹4.72L` vs `₹4.48L`); ₹18.40L fee+lab remains costly |
| **U16** | LPU | Affordability & Value | `6.8 → 7.4` (**+0.6**) | Standard CSE (AI & ML) base is ₹12.80L flat vs Phase 1's ₹16.00L Honours track |
| **U17** | BIT Mesra | Affordability & Value | `7.6 → 7.9` (**+0.3**) | Official AY 2025–26 batch PDF is ₹14.14L vs Phase 1's 2026–27 ₹15.64L |
| **U20** | Sathyabama | Placements & Internships | `7.1 → 6.4` (**−0.7**) | Official `IR-E-U-0474` AY 2023–24 is `53.6%` (`₹6.00L`) vs conflicting `93.8%` (`₹6.30L`) |

---

## 5. Updated Top 25 Comparative Ranking (`Evaluation`)

*Evidence-based comparative assessments, not official rankings.*

| Rank | ID | University | Total (/100) | Phase 1 Total | Confidence (P1 → P2) | Deep URLs |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | U01 | BITS Pilani | **87.60** | 87.60 | High | 6/7 |
| 2 | U03 | Vellore Institute of Technology (VIT) | **80.60** | 80.60 | High → **Medium** | 7/7 |
| 3 | U12 | SASTRA University | **80.35** | 80.35 | High | 5/7 |
| 4 | U05 | Amrita Vishwa Vidyapeetham | **79.00** | 79.00 | High → **Medium** | 6/7 |
| 5 | U06 | Thapar Institute of Eng. & Tech. | **78.50** | 78.50 | High | 5/7 |
| 6 | U17 | Birla Institute of Technology, Mesra | **76.60** | 76.15 | High | 6/7 |
| 7 | U16 | Lovely Professional University (LPU) | **76.40** | 75.50 | High | 5/7 |
| 8 | U02 | SRMIST, Kattankulathur | **74.85** | 74.85 | High | 7/7 |
| 9 | U15 | Symbiosis International (SIT Pune) | **74.60** | 74.60 | High | 6/7 |
| 10 | U07 | Chandigarh University | **74.00** | 74.00 | High | 7/7 |
| 11 | U09 | KL University (KLEF) | **73.70** | 74.40 | Medium | 7/7 |
| 12 | U10 | KIIT | **72.25** | 72.25 | High | 7/7 |
| 13 | U19 | Manipal University Jaipur | **71.55** | 71.55 | High | 6/7 |
| 14 | U08 | Kalasalingam (KARE) | **70.65** | 70.65 | Medium → **High** | 7/7 |
| 15 | U18 | Graphic Era (Deemed) | **70.25** | 70.25 | High → **Medium** | 6/7 |
| 16 | U04 | Siksha 'O' Anusandhan (SOA) | **69.95** | 69.95 | Medium → **High** | 5/7 |
| 17 | U20 | Sathyabama Institute | **69.70** | 71.10 | Medium | 4/7 |
| 18 | U13 | UPES, Dehradun | **69.45** | 69.45 | Medium | 7/7 |
| 19 | U25 | Chitkara University | **69.10** | 69.10 | Medium | 5/7 |
| 20 | U22 | Vignan's Foundation (VFSTR) | **67.95** | 67.95 | High → **Low** | 1/7 |
| 21 | U11 | Amity University, Noida | **66.20** | 66.20 | Medium → **High** | 6/7 |
| 22 | U23 | JAIN (Deemed-to-be University) | **64.90** | 64.90 | High | 5/7 |
| 23 | U21 | Christ University | **64.70** | 64.70 | High → **Medium** | 6/7 |
| 24 | U14 | SIMATS (Saveetha) | **63.05** | 61.20 | Low → **Medium** | 6/7 |
| 25 | U24 | Vel Tech | **62.50** | 62.50 | High → **Medium** | 7/7 |

*Cohort Summary:* Highest **87.60** · Average **72.34** · Lowest **62.50** · Tiers: `3` Premier (≥80), `4` Strong (75–79.99), `8` Competitive (70–74.99), `10` Developing (<70).

---

## 6. Unsupported / Unavailable Claims & Remaining Limitations

1. **Direct NIRF PDF Fetch:** `nirfindia.org` blocks automated HTTP clients (`403 Forbidden`); all `IR-E-*` PDF URLs and rows were verified via indexed web search results rather than direct PDF binary download.
2. **Branch-Specific AI/ML Placements:** None of the 25 universities publish audited, NIRF-verified standalone **AI/ML branch-only** median salaries and cohort denominators.
3. **Login-Gated / Unindexed Official Fee Schedules:**
   - **Sathyabama (`U20`):** Strictly login-gated on `feeportal.sathyabama.ac.in`.
   - **Thapar (`U06`):** Continuing-student annual escalation circulars sit behind Web Kiosk login.
   - **Christ (`U21`):** Exact AY 2025–26 year-by-year INR table not crawlable on `christuniversity.in`.
   - **UPES (`U13`):** Official verbatim table retrieved covers SoAE (`₹20.40L`), not CSE (AI & ML) specifically.
4. **Missing Deep Evidence URLs (`22` of `175` slots marked `Not Verified (No Deep URL)`):** Notably `U22` Vignan (`6/7` dynamic portal pages unverified as standalone HTML), `U12` SASTRA (placements & industry collaboration pages), `U04` SOA (AI lab & industry pages), and standalone AI lab pages for several universities.
5. **Minor NIRF Row Ambiguities:** `U12` SASTRA (`higher_studies=131`), `U13` UPES (`higher_studies=8`), `U18` Graphic Era (`higher_studies` blank), `U14` SIMATS snippet wording, and `U25` Chitkara conflicting marketing medians should be double-checked visually if/when PDFs are manually downloaded in a browser.

---

## 7. Formula & Workbook Validation Results (Microsoft Excel COM 16.0)

- **Sheets Verified (`6/6`):** `University_Master (32×13)`, `Evaluation (41×21)`, `Placement_Data (55×16)`, `Fees_Data (32×15)`, `Sources (182×7)`, `Methodology (40×5)`.
- **Formula Error Scan:** **`0` errors** (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`, `#NULL!`).
- **Weight Sum Check:** `Evaluation!J7 = 100%` (`✓ 100% VALID`), `Methodology!B20 = 100%`.
- **Dynamic Sensitivity Tests (in memory, unsaved):**
  - `Fees_Data!E8` (BITS Pilani escalation `5.0% → 6.0%`): `J8` updated `₹23,70,569 → ₹24,06,039` (`+₹35,470`).
  - `Evaluation!C9` (BITS Pilani Academic Reputation `9.5 → 10.0`): `J9` updated `87.60 → 88.10` (`+0.50`).
- **URL Quality:** `0` `vertexaisearch` redirect links across all 6 sheets.
