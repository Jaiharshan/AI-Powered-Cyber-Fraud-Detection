# 🛡️ AI-Powered Cyber Fraud Detection

An intelligent cybersecurity platform for detecting phishing attempts, fraudulent messages, malicious URLs, and suspicious communications using machine learning and automated incident response workflows.

## 🚀 Features

- Real-time fraud detection
- URL risk analysis
- Email phishing detection
- Automated incident escalation
- Priority-based incident management (P1–P4)
- Batch CSV/TXT scanning
- Export incidents as CSV or JSON

## 🛠️ Tech Stack

- Python
- Streamlit
- Scikit-learn
- Pandas
- NumPy

## 📂 Project Structure
```
CyberFraudDetection/
├── app.py
├── train_model.py
├── utils.py
├── core/
├── dataset/
└── artifacts/
```

## ⚙️ Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train_model.py          # creates model.pkl and vectorizer.pkl
streamlit run app.py
```

Run the tests with `python -m unittest discover -s tests -t .`

## 🔒 Security Notes

- The app listens on `127.0.0.1` only (see `.streamlit/config.toml`). It has no login, so do not expose it to a network.
- CSV downloads escape cells that a spreadsheet would otherwise run as formulas.
- `model.pkl` and `vectorizer.pkl` are pickle files, which can run code when loaded. Only use files you trained or trust.
