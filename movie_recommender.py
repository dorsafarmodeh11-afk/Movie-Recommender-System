
"""
سیستم پیشنهاددهنده فیلم (ترکیبی: محتوامحور + فیلترینگ مشارکتی)
داده‌ها نمونه و ساختگی هستند.
"""

import sys
from math import sqrt
import arabic_reshaper
from bidi.algorithm import get_display


# تابع اصلاح نمایش متن فارسی
def fa(text):
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)


# فیلم -> ژانرها
MOVIES = {
    "Inception": {"SciFi", "Action", "Thriller"},
    "Interstellar": {"SciFi", "Drama", "Adventure"},
    "The Matrix": {"SciFi", "Action"},
    "The Dark Knight": {"Action", "Crime", "Thriller"},
    "Se7en": {"Crime", "Thriller", "Mystery"},
    "Titanic": {"Romance", "Drama"},
    "The Notebook": {"Romance", "Drama"},
    "Toy Story": {"Animation", "Comedy", "Adventure"},
    "Up": {"Animation", "Adventure", "Drama"},
    "The Hangover": {"Comedy"},
}


# کاربر -> امتیازها (۱ تا ۵)
RATINGS = {
    "Ali": {
        "Inception": 5,
        "The Matrix": 5,
        "The Dark Knight": 4,
        "Titanic": 2
    },

    "Sara": {
        "Titanic": 5,
        "The Notebook": 5,
        "Up": 4,
        "Inception": 2
    },

    "Reza": {
        "Inception": 4,
        "Interstellar": 5,
        "The Matrix": 4,
        "Se7en": 4
    },

    "Mina": {
        "Toy Story": 5,
        "Up": 5,
        "The Hangover": 3,
        "Interstellar": 4
    },

    "Nima": {
        "The Dark Knight": 5,
        "Se7en": 5,
        "Inception": 4,
        "The Hangover": 2
    },
}


# محاسبه شباهت کسینوسی
def cosine(a, b):

    dot = sum(
        a[k] * b[k]
        for k in a.keys() & b.keys()
    )

    norm = (
        sqrt(sum(v * v for v in a.values()))
        *
        sqrt(sum(v * v for v in b.values()))
    )

    return dot / norm if norm else 0.0


# روش محتوامحور
def content_scores(user):

    profile = {}

    for movie, r in RATINGS[user].items():

        for g in MOVIES[movie]:

            profile[g] = profile.get(g, 0) + (r - 3)

    return {
        m: max(0.0, cosine(profile, dict.fromkeys(g, 1)))
        for m, g in MOVIES.items()
        if m not in RATINGS[user]
    }


# روش فیلترینگ مشارکتی
def collaborative_scores(user):

    sims = {
        u: cosine(RATINGS[user], r)
        for u, r in RATINGS.items()
        if u != user
    }

    scores = {}

    for m in MOVIES:

        if m in RATINGS[user]:
            continue

        raters = [
            u for u in sims
            if m in RATINGS[u]
        ]

        total = sum(sims[u] for u in raters)

        if total:

            scores[m] = (
                sum(
                    sims[u] * RATINGS[u][m]
                    for u in raters
                ) / total / 5
            )

    return scores


# ترکیب دو روش و تولید پیشنهاد نهایی
def recommend(user, n=3, alpha=0.5):

    c = content_scores(user)
    f = collaborative_scores(user)

    final = {
        m: alpha * c[m] + (1 - alpha) * f.get(m, 0)
        for m in c
    }

    return sorted(
        final.items(),
        key=lambda x: -x[1]
    )[:n]


# نمایش پیشنهادها
def show(user):

    print("\n" + "=" * 50)

    print(fa(f"کاربر: {user}"))

    print(
        fa("امتیازهای قبلی:")
        + " "
        + ", ".join(
            f"{m} ({r})"
            for m, r in RATINGS[user].items()
        )
    )

    print(fa("پیشنهادها:"))

    for i, (m, s) in enumerate(recommend(user), 1):

        genres = ", ".join(sorted(MOVIES[m]))

        print(
            f"  {i}. {m} - "
            f"{fa('امتیاز')} {s:.2f} - "
            f"{fa('ژانر')}: {genres}"
        )


# اجرای برنامه
if __name__ == "__main__":

    sys.stdout.reconfigure(encoding="utf-8")

    print(fa("=== سیستم پیشنهاددهنده فیلم ==="))

    for user in RATINGS:
        show(user)
