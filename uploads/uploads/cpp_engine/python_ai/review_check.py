import sys
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

TRAIN_DATA = [
    ("Best product ever buy now amazing 100% wow super!", 1),
    ("Super fast delivery great item must buy today awesome", 1),
    ("Amazing superb awesome nice good best product ever", 1),
    ("10/10 best purchase of my life buy immediately wow", 1),
    ("Must buy best quality superb awesome nice product", 1),
    ("Good battery life, though the plastic feels slightly cheap.", 0),
    ("Works as expected for the price. Arrived in two days.", 0),
    ("Stopped working after three weeks of normal daily use.", 0),
    ("Decent build quality, fits well, color is slightly darker than photo.", 0),
    ("Packaging was damaged on arrival, but the device runs smoothly.", 0)
]

def main():
    if len(sys.argv) < 2:
        return

    texts = [x[0] for x in TRAIN_DATA]
    labels = [x[1] for x in TRAIN_DATA]

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    X_train = vectorizer.fit_transform(texts)
    clf = LogisticRegression().fit(X_train, labels)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        reviews = [line.strip() for line in f if line.strip()]

    if not reviews:
        print("FAKE_COUNT=0 of 0")
        print("SENTIMENT_PATTERN=No reviews provided")
        print("TRUST_SCORE=0")
        print("REVIEW_DETAILS_JSON=[]")
        return

    X_test = vectorizer.transform(reviews)
    preds = clf.predict(X_test)
    probs = clf.predict_proba(X_test)
    fake_count = int(sum(preds))

    details = []
    for text, pred, prob in zip(reviews, preds, probs):
        is_fake = int(pred) == 1
        conf = int(round((prob[1] if is_fake else prob[0]) * 100))
        details.append({
            "text": text,
            "label": "Fake / Bot Spam" if is_fake else "Genuine Review",
            "isFake": is_fake,
            "confidence": f"{conf}%"
        })

    exclamations = sum(1 for r in reviews if r.count("!") >= 2)
    sentiment_note = "Robotic / Over-hyped" if (fake_count > len(reviews) / 2 or exclamations > 1) else "Balanced & Natural"
    trust_score = max(0, 100 - int((fake_count / len(reviews)) * 100))

    print(f"FAKE_COUNT={fake_count} of {len(reviews)} flagged")
    print(f"SENTIMENT_PATTERN={sentiment_note}")
    print(f"TRUST_SCORE={trust_score}")
    print("REVIEW_DETAILS_JSON=" + json.dumps(details))

if __name__ == "__main__":
    main()
