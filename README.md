# TrustLens AI — Fake Product Review & Image Authenticator

A full-stack, multi-language e-commerce fraud detection web application combining **Java**, **C++**, and **Python (OpenCV, PyTorch CNN, NLP & GPT)** to detect synthetic customer reviews and manipulated product images.

## Key Features
- **High-Speed C++ Hash-Map Engine:** Tokenizes review text in O(n) time using `std::unordered_map` to detect exact copy-paste duplicates and repetitive spam keywords.
- **Image Forensics (OpenCV):** Measures Laplacian variance for blurriness and performs **Error Level Analysis (ELA)** to flag digitally altered product photos.
- **Deep Learning Verification (PyTorch MobileNetV2):** Classifies uploaded product images and validates alignment with the expected product category.
- **NLP & ML Review Classifier (Scikit-Learn):** Uses `TfidfVectorizer` (1–2 n-grams) and `LogisticRegression` to flag bot-generated reviews, display per-review verdicts, and compute a 0–100% Trust Score.
- **AI Forensic Advisor (GPT):** Generates a plain-English summary and buyer recommendation.
- **User Authentication & Persistent History:** SHA-256 password hashing and SQLite database storage (`authenticator.db`) with printable PDF report export.

## Project Structure
```text
FakeProductWeb/
├── frontend/
│   ├── index.html             # Home, Login/Signup, Scanner Dashboard & Report UI
│   ├── style.css              # Animations, Circular Trust Gauge & Print Certificate CSS
│   └── app.js                 # Base64 payload handling, Auth state & Fetch API
└── backend/
    ├── java_server/
    │   └── WebServer.java     # Built-in HTTP Server & ProcessBuilder orchestrator
    ├── cpp_engine/
    │   └── fast_duplicate.cpp # C++ unordered_map tokenizer & duplicate detector
    ├── python_ai/
    │   ├── auth_db.py         # SQLite user authentication & scan history manager
    │   ├── image_check.py     # OpenCV (Laplacian + ELA) & PyTorch MobileNetV2 CNN
    │   ├── review_check.py    # Scikit-Learn TF-IDF NLP & Logistic Regression model
    │   └── gpt_summary.py     # AI Forensic Summary & buyer recommendation
    └── uploads/
        └── setup_db.py        # SQLite database schema & demo seed script
