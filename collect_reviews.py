"""
Collect raw Google Play reviews of popular Saudi apps from the Saudi store.

Run once from the repository root:
    pip install google-play-scraper pandas
    python collect_reviews.py

Outputs (left deliberately raw -- all cleaning happens in the notebook):
    data/raw_reviews.csv   one row per review
    data/apps.csv          one row per app (metadata at collection time)

Notes
- Reviewer names and profile images are NOT saved (privacy).
- If an app ID below fails, open the app on play.google.com, copy the text
  after "id=" in the URL, and replace it in the APPS list.
"""

import os
import time
from datetime import datetime, timezone

import pandas as pd
from google_play_scraper import Sort, app, reviews
from google_play_scraper.exceptions import ReviewPageError

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
REVIEWS_PER_APP = 3000      # 3,000 x ~12 apps is about 36,000 reviews
LANG = "ar"                 # Arabic interface (English reviews still come through)
COUNTRY = "sa"              # Saudi Play Store
OUT_DIR = "data"

# (app_id, sector, name). Sector is our own label and becomes a predictor.
APPS = [
    # Government services
    ("sa.gov.moi", "government", "Absher"),
    ("sa.gov.nic.tawakkalna", "government", "Tawakkalna"),
    ("com.lean.sehhaty", "government", "Sehhaty"),
    ("sa.gov.nic.myid", "government", "Nafath"),
    # Food delivery
    ("com.hungerstation.android.web", "food_delivery", "HungerStation"),
    ("net.jahez", "food_delivery", "Jahez"),
    ("com.mrsool", "food_delivery", "Mrsool"),
    # Banking / payments
    ("com.alrajhiretailapp", "banking", "Al Rajhi Bank"),
    ("com.stc.pay", "banking", "stc bank"),  # returned 0 reviews on 9 Dec 2026; kept for transparency
    # Transport / shopping
    ("com.careem.acma", "transport", "Careem"),
    ("com.noon.buyerapp", "shopping", "noon"),
]


def get_app_info(app_id):
    info = app(app_id, lang=LANG, country=COUNTRY)
    return {
        "app_id": app_id,
        "app_title": info.get("title"),
        "genre": info.get("genre"),
        "developer": info.get("developer"),
        "app_score": info.get("score"),
        "app_ratings_count": info.get("ratings"),
        "app_reviews_count": info.get("reviews"),
        "min_installs": info.get("minInstalls"),
        "content_rating": info.get("contentRating"),
        "released": info.get("released"),
        "last_updated": info.get("lastUpdatedOn"),
        "current_version": info.get("version"),
    }


def get_reviews(app_id, n):
    """Fetch up to n newest reviews, keeping partial results if a page fails."""
    collected, token = [], None
    while len(collected) < n:
        try:
            batch, token = reviews(
                app_id, lang=LANG, country=COUNTRY, sort=Sort.NEWEST,
                count=min(500, n - len(collected)), continuation_token=token,
            )
        except ReviewPageError as e:      # partial page: keep what we got
            collected.extend(e.result)
            break
        if not batch:
            break
        collected.extend(batch)
        if token is None or token.token is None:
            break
        time.sleep(1)                     # be polite to the server
    return collected[:n]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    app_rows, review_rows, failed = [], [], []

    for app_id, sector, name in APPS:
        try:
            meta = get_app_info(app_id)
        except Exception as e:
            print(f"[WARN] {name}: could not read app details -> {type(e).__name__}: {str(e)[:200]}")
            meta = {"app_id": app_id, "app_title": name}
        if not meta.get("app_title"):
            meta["app_title"] = name
        meta["sector"] = sector
        meta["collected_at_utc"] = collected_at
        app_rows.append(meta)

        try:
            revs = get_reviews(app_id, REVIEWS_PER_APP)
        except Exception as e:
            print(f"[FAIL] {name}: could not read reviews -> {type(e).__name__}: {str(e)[:300]}")
            failed.append(app_id)
            app_rows.pop()
            continue
        for r in revs:
            review_rows.append({
                "review_id": r.get("reviewId"),
                "app_id": app_id,
                "content": r.get("content"),
                "score": r.get("score"),
                "thumbs_up_count": r.get("thumbsUpCount"),
                "review_created_version": r.get("reviewCreatedVersion"),
                "at": r.get("at"),
                "reply_content": r.get("replyContent"),
                "replied_at": r.get("repliedAt"),
            })
        print(f"[OK]   {name} ({app_id}): {len(revs)} reviews")

    pd.DataFrame(app_rows).to_csv(f"{OUT_DIR}/apps.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(review_rows).to_csv(f"{OUT_DIR}/raw_reviews.csv", index=False, encoding="utf-8-sig")
    print(f"\nSaved {len(review_rows)} reviews from {len(app_rows)} apps to {OUT_DIR}/")
    if failed:
        print("These apps failed:", failed)
        print("If ALL failed with a CERTIFICATE / SSL error, see the README troubleshooting section.")


if __name__ == "__main__":
    main()
