# 🏥 AI Medical Symptom Checker

An AI-powered desktop application that predicts medical conditions from symptoms using **NLP** and **Machine Learning**.

---

## 📁 Project Structure

```
symptom_checker/
│
├── main.py                    ← Launch the application
├── train_model.py             ← Train the ML model manually
├── requirements.txt           ← Python dependencies
│
├── data/
│   └── symptoms_dataset.csv   ← Training dataset (60+ diseases)
│
├── models/                    ← Saved ML model files (auto-generated)
│   ├── rf_model.pkl
│   ├── tfidf_vectorizer.pkl
│   ├── label_encoder.pkl
│   └── disease_meta.pkl
│
├── nlp/
│   └── processor.py           ← NLP pipeline (tokenize, lemmatize, stopwords)
│
├── ml/
│   └── model.py               ← Random Forest + TF-IDF training & prediction
│
├── db/
│   └── database.py            ← SQLite / SQL Server database manager
│
├── ui/
│   ├── main_window.py         ← Patient symptom checker UI
│   ├── admin_dashboard.py     ← Admin analytics dashboard
│   └── patient_history.py     ← Patient history viewer
│
├── utils/
│   └── exporter.py            ← Excel / CSV export utilities
│
└── exports/                   ← Exported reports saved here
```

---

## ⚙️ Setup Instructions

### Step 1: Install Python
Download and install **Python 3.10+** from https://python.org

### Step 2: Install Dependencies
Open a terminal in the project folder and run:
```bash
pip install -r requirements.txt
```

> **NLTK resources** are downloaded automatically on first run.

### Step 3: Train the Model
```bash
python train_model.py
```
This trains the Random Forest model and saves it to the `models/` folder.
> This only needs to be done **once** (or when you update the dataset).

### Step 4: Launch the Application
```bash
python main.py
```

---

## 🖥️ Features

| Feature | Description |
|---------|-------------|
| 🩺 Symptom Selection | 60+ checkboxes with live search filter |
| ✍️ Free Text Input | Describe symptoms in natural language |
| 🤖 AI Prediction | Top 3 diseases with confidence scores |
| ⚠️ Severity Rating | Low / Medium / High / Critical |
| 👨‍⚕️ Specialist Suggestion | Recommended doctor type |
| 📋 Recommendations | Tailored action advice |
| 💾 Patient History | All diagnoses stored in database |
| ⚙️ Admin Dashboard | Analytics, logs, export |
| 📊 Export | Excel (.xlsx) and CSV reports |

---

## 🗄️ Database Configuration

**Default:** SQLite (no setup required, works offline)

**SQL Server (Optional):**
Edit `db/database.py` and set:
```python
_db = DatabaseManager(
    use_sqlserver=True,
    sqlserver_config={
        'server': 'YOUR_SERVER',
        'database': 'SymptomCheckerDB',
        'username': 'sa',
        'password': 'YOUR_PASSWORD'
    }
)
```
Install ODBC Driver 17 for SQL Server from Microsoft.

---

## 🔐 Admin Access

Default credentials:
- **Username:** `admin`
- **Password:** `admin123`

Access via: Menu → Admin → Admin Dashboard

---

## 🧠 ML Pipeline

1. **Dataset:** CSV with disease, symptoms, severity, specialist
2. **NLP:** Lowercase → Tokenize → Remove stopwords → Lemmatize
3. **Features:** TF-IDF with bigrams (1,2) → 2000 features
4. **Model:** Random Forest (200 trees, n_jobs=-1)
5. **Output:** Top 3 predictions with probability scores

---

## 📦 Adding More Diseases

Edit `data/symptoms_dataset.csv` and add rows:
```csv
Disease Name,symptom1 symptom2 symptom3,Severity,Specialist Name
```

Then retrain: Menu → Admin → Retrain Model

---

## ⚠️ Disclaimer

> This application is developed **for educational purposes only**.
> It is **not a substitute** for professional medical diagnosis or treatment.
> Always consult a qualified healthcare professional.

---

## 🛠️ Technologies

- **Python 3.10**
- **Scikit-learn** — Random Forest Classifier
- **NLTK** — NLP preprocessing
- **TF-IDF** — Feature extraction with bigrams
- **Tkinter** — Desktop GUI
- **SQLite / SQL Server** — Patient data storage
- **openpyxl** — Excel export
