# Password Strength Classifier (ML + Flask Web App)

An end-to-end machine learning password strength classification system that evaluates and categorizes passwords using character-level n-gram TF-IDF features combined with domain-specific structural and weak-pattern features. The trained `LinearSVC` model is deployed inside a Flask web application (`pwcheck/app.py`) for interactive, real-time testing in the browser.

## 1. Project Highlights & Architecture

Traditional password checkers often rely only on basic rules like minimum length or whether at least one number or symbol exists. This project takes a data-driven machine learning approach by combining two complementary feature representations:

### 1.1 Character N-gram TF-IDF (`ngram_range=(2, 4)`)

- Captures character sequences, sub-word fragments, common prefixes/suffixes, and recurring substrings frequently seen in real-world passwords.

### 1.2 Structural & Weak-Pattern Features

- Extracts engineered numerical and structural attributes from passwords, including length, character category counts and proportions (lowercase, uppercase, digits, special characters), sequential runs, repeated characters, year patterns, and weak/predictable patterns.

### 1.3 Model Training, Comparison & Selection

- Multiple classification models were trained, compared, and evaluated using test accuracy, macro F1 score, confusion matrix inspection, and error analysis.
- **`LinearSVC`** achieved the strongest performance with **`0.9987` test accuracy** and **`0.9981` macro F1 score**, and was selected as the final production model.

### 1.4 Flask Web Application

- Loads the serialized model and TF-IDF vectorizer artifacts via `joblib` and serves predictions through a clean web interface (`templates/index.html`, `static/style.css`, and `static/app.js`).

## 2. Repository Structure

```text
Password-Strength-Classifier-Checker/
├── Untitled0.ipynb                          # Google Colab notebook (data loading, EDA, preprocessing, feature engineering, training, evaluation, error analysis)
└── pwcheck/
    ├── app.py                               # Flask web application entry point & prediction route
    ├── best_password_svm_model.joblib       # Saved best-performing LinearSVC model
    ├── password_tfidf_vectorizer.joblib     # Saved fitted TF-IDF character n-gram vectorizer
    ├── requirements.txt                     # Python package dependencies
    ├── README.md                            # Folder-level documentation
    ├── templates/
    │   └── index.html                       # Web UI template
    └── static/
        ├── style.css                        # Frontend styling
        └── app.js                           # Client-side interaction logic
```

## 3. Workflow Stages (Completed in Google Colab)

### 3.1 Data Collection & Loading

- Loaded data_clean.csv from Google Drive (password strength project folder).

### 3.2 Data Preprocessing & Cleaning

- Handled missing/invalid entries, standardized password strings, and verified target strength labels.

### 3.3 Exploratory Data Analysis (EDA)

- Examined class distribution across password strength tiers, length distributions, and character composition patterns.

### 3.4 Feature Engineering

- Combined character n-gram TF-IDF (ngram_range=(2, 4)) with engineered structural and weak-pattern features.

### 3.5 Model Training & Evaluation

- Trained and compared candidate models, evaluated using test accuracy and macro F1 (0.9987 accuracy and 0.9981 macro F1 for LinearSVC), analyzed the confusion matrix, and performed error analysis on misclassified samples.

### 3.6 Artifact Serialization

- Exported best_password_svm_model.joblib and password_tfidf_vectorizer.joblib for use in the Flask web application.

## 4. Model Performance Summary

| Metric | Value | Notes |
|---|---|---|
| Selected Model | LinearSVC | Best overall balance across classes |
| Test Accuracy | 0.9987 | Evaluated on held-out test set |
| Macro F1 Score | 0.9981 | Accounts for balanced performance across strength categories |
| N-gram Range | (2, 4) | Character-level TF-IDF |

## 5. Local Setup & Running the Web App

### 5.1 Prerequisites

- Python 3.x installed
- Project files located in pwcheck/ (including best_password_svm_model.joblib and password_tfidf_vectorizer.joblib)

### 5.2 Steps to Run in VS Code / Terminal

**Step 1: Move into the pwcheck directory**

```bash
cd pwcheck
```

**Step 2: Install required dependencies**

```bash
pip install -r requirements.txt
```

**Step 3: Run the Flask application**

```bash
python app.py
```

**Step 4: Open the web app in your browser**

Visit http://127.0.0.1:5000 and enter passwords to inspect strength predictions.

## 6. Notes on Dataset & Reproducibility

### 6.1 Dataset Source

- The dataset (data_clean.csv) is referenced from Google Drive (password strength project) inside Untitled0.ipynb.

### 6.2 Feature Consistency

- If you retrain or modify features in the notebook, make sure the feature extraction logic in Untitled0.ipynb stays aligned with how pwcheck/app.py prepares inputs before calling .predict().
