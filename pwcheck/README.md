# Password Strength Checker (Flask)

Uses your pre-trained LinearSVC + TF-IDF files. No retraining.

## Folder layout
```
pwcheck/
├── app.py
├── requirements.txt
├── best_password_svm_model.joblib        <- from Colab
├── password_tfidf_vectorizer.joblib      <- from Colab
├── templates/index.html
└── static/ (style.css, app.js)
```

## Setup (VS Code terminal)
```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

Note: requirements.txt pins scikit-learn==1.6.1 because that is the version
the model files were saved with. A different version may give warnings or
different results.
