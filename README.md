# What Makes Saudi App Users Unhappy? Predicting Negative Google Play Reviews

**Course:** CS3072 – Data Science Using Python · Final Project · Fall 2026  
**Institution:** Effat University, College of Engineering  
**Team:** Reman Almarri (S24109297) · Ghaliah Badokhon (S24109427) · Sarah Alharbi (S23108381) · Ward Shakir (S24109277)  
**Report:** [`report.ipynb`](report.ipynb)

We collected reviews of popular Saudi apps (government services, food delivery, banking, transport, shopping) from the **Saudi Google Play Store** and built a classification model that predicts whether a review is **negative (1–2 stars)**. We then use permutation importance and partial dependence plots to see which factors drive negative reviews, and compare government apps with commercial ones.

## Repository structure

```
├── README.md              project overview + codebook (this file)
├── requirements.txt       Python packages
├── collect_reviews.py     data collection script (run once)
├── report.ipynb           final report: runs top-to-bottom to reproduce every result
├── presentation/
│   └── final_presentation.pdf   final presentation slides
└── data/
    ├── raw_reviews.csv    raw reviews exactly as collected (one row per review)
    └── apps.csv           app metadata at collection time (one row per app)
```

## How to reproduce

```bash
pip install -r requirements.txt
python collect_reviews.py        # only needed to re-collect; data/ already contains our snapshot
jupyter notebook report.ipynb    # Kernel -> Restart & Run All
```

Data were collected on **9 December 2026** with `google-play-scraper` (Saudi store, `country="sa"`, `lang="ar"`, newest reviews first). Reviewer names and profile pictures were **not** collected. Review texts are in the original language written by users (mostly Arabic); all code, documentation and analysis are in English.

**What we got:** 3,000 newest reviews each for 10 apps (30,000 reviews): Absher, Tawakkalna, Sehhaty, Nafath (government), HungerStation, Jahez, Mrsool (food delivery), Al Rajhi (banking), Careem (transport) and noon (shopping). stc bank is listed in `collect_reviews.py` but returned **0 reviews** from the Saudi store, so it has a row in `apps.csv` but no reviews. Google Play returned no metadata for Tawakkalna (empty fields in `apps.csv`).

## Key results

| | Value |
|---|---|
| Final model | Histogram gradient boosting |
| Test accuracy | 0.84 (baseline 0.69) |
| F1, negative reviews | 0.77 (baseline 0.00) |
| Recall / precision, negative | 0.87 / 0.69 |
| Most important predictor | praise words (`kw_praise`) |
| Negative share by sector | government 16%, banking 18%, shopping 32%, food delivery 47%, transport 49% |

**Discussion:** Government apps receive the fewest negative reviews (16%), while transport and food delivery apps receive the most (49% and 47%, respectively). The model outperforms the 0.69 baseline with an accuracy of 0.84 and captures 87% of negative reviews, with praise words as the strongest predictor.

### Troubleshooting (macOS)
If every app fails with `CERTIFICATE_VERIFY_FAILED` or another SSL error, Python cannot verify secure websites yet. Fix it once with:
```bash
open "/Applications/Python 3.$(python3 -c 'import sys;print(sys.version_info.minor)')/Install Certificates.command"
# or, if that file doesn't exist:
pip3 install --upgrade certifi
```
Then run `python3 collect_reviews.py` again.

## Codebook

### `data/raw_reviews.csv` (raw, one row per review)

| Variable | Type | Description |
|---|---|---|
| `review_id` | string | Google Play's unique review ID |
| `app_id` | string | Android package name of the app (e.g. `sa.gov.moi`) |
| `content` | text | Review text as written (Arabic, English, or mixed) |
| `score` | integer 1–5 | Star rating given by the reviewer |
| `thumbs_up_count` | integer ≥ 0 | Number of users who marked the review as helpful |
| `review_created_version` | string | App version the reviewer was using (often missing) |
| `at` | datetime | When the review was posted |
| `reply_content` | text | Developer's reply, if any (**not used as a predictor**, see leakage note) |
| `replied_at` | datetime | When the developer replied, if any (**not used as a predictor**) |

### `data/apps.csv` (one row per app)

| Variable | Type | Description |
|---|---|---|
| `app_id` | string | Android package name (join key) |
| `app_title` | string | App name on the Saudi store |
| `sector` | categorical | Our label: `government`, `food_delivery`, `banking`, `transport`, `shopping` |
| `genre` | categorical | Google Play category |
| `developer` | string | Developer name |
| `app_score` | continuous | App's average rating at collection time |
| `app_ratings_count` | integer | Total number of ratings |
| `app_reviews_count` | integer | Total number of written reviews |
| `min_installs` | integer | Minimum install count shown on the store |
| `content_rating` | categorical | Age rating |
| `released`, `last_updated` | date | Release and last-update dates |
| `current_version` | string | Current version (may be "Varies with device") |
| `collected_at_utc` | datetime | When we collected the data |

### Modelling variables (built in `report.ipynb`)

**Outcome**

| Variable | Type | Definition |
|---|---|---|
| `negative` | binary | 1 if `score` ≤ 2, else 0 |

**Predictors**

| Variable | Type | Definition |
|---|---|---|
| `char_length` | discrete | Number of characters in the review |
| `word_count` | discrete | Number of words |
| `avg_word_length` | continuous | Characters ÷ words |
| `emoji_count` | discrete | Number of emoji |
| `exclamation_count` | discrete | Number of `!` |
| `question_count` | discrete | Number of question marks (Latin or Arabic) |
| `digit_count` | discrete | Number of digits |
| `has_elongation` | binary | A character repeated 3+ times (e.g. "baaad") |
| `arabic_ratio` | continuous | Share of characters that are Arabic letters |
| `language` | categorical | `arabic`, `english`, `mixed`, or `none` (emoji/numbers only) |
| `kw_update` | binary | Mentions updates (Arabic or English) |
| `kw_login` | binary | Mentions login, registration, Nafath, OTP |
| `kw_crash` | binary | Mentions crashing, freezing, errors, "won't open" |
| `kw_slow` | binary | Mentions slowness |
| `kw_money` | binary | Mentions money, payment, fees, refunds |
| `kw_support` | binary | Mentions customer service or support |
| `kw_praise` | binary | Contains praise words ("excellent", "wonderful", "thanks", "good" …, in Arabic or English) |
| `thumbs_up_count` | discrete | Helpful votes |
| `hour` | discrete 0–23 | Hour the review was posted |
| `day_of_week` | categorical | Day the review was posted |
| `is_weekend` | binary | Posted on Friday or Saturday |
| `review_age_days` | continuous | Days between the review and the newest review in the data |
| `version_missing` | binary | App version not recorded |
| `on_newest_version` | binary | Reviewer used the newest version observed for that app |
| `sector` | categorical | App sector (see above) |
| `app` | categorical | App name |

**Leakage note:** developer replies (`reply_content`, `replied_at`) are excluded from the model because developers reply mainly to complaints, so a reply is a consequence of the review being negative rather than a cause.

## Data source and license
Reviews are public Google Play content collected for non-commercial academic research. Only aggregate results are reported; no reviewer identities are stored.

sarah alharbi: Data section + REMADME
