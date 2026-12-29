# 🛡️ AI-Powered Cyber Fraud Detection

**Paste a message or link and see how risky it is, why, and what to do next.**

![A phishing message scored as critical risk, with the reasons](docs/images/app.png)

*A made-up phishing message, scanned in the app.*

## What it does

- **Live Scanner:** checks one message, email body or URL
- **Batch Scanner:** checks a whole CSV or TXT file
- **Ops Center:** queues risky items as incidents, with priority P1 to P4, and exports them as CSV or JSON

It never gives a score alone. Each result lists the signals that caused it, such as "Prize-bait phrasing is present".

## How it works

```mermaid
flowchart LR
    A[Message or URL] --> B{Which type?}
    B -->|Text| C[Spam model]
    B -->|Text| D[Text rules]
    B -->|URL| E[URL rules]
    C --> F[Risk score]
    D --> F
    E --> F
    F --> G[Low, Medium, High or Critical]
    G -->|Above your threshold| H[Incident, P4 to P1]
```

- **Spam model:** TF-IDF word features with logistic regression
- **Text rules:** urgent wording, prize bait, embedded links, link shorteners and similar signs
- **URL rules:** IP address instead of a name, risky words, unusual domains and similar signs

## Results

The model was trained on 4,126 messages and tested on 1,032 it had never seen. About 12% of the dataset is spam.

![Model scores](docs/images/model-scores.png)

Accuracy looks high partly because most messages are normal. The table below is more telling: of 128 spam messages it caught 121 and missed 7, with 5 false alarms.

<p align="center"><img src="docs/images/confusion-matrix.png" alt="899 normal messages correct, 5 false alarms, 7 spam missed, 121 spam caught" width="560"></p>

### What the model learned

![Words that most raise the spam score](docs/images/top-words.png)

**Know the limits.** Words such as "txt", "150p" and "uk" show the training data is mostly UK text-message spam. These scores apply to messages like those. Modern phishing emails can look very different, which is why the rules run alongside the model. The URL rules have not been measured on a dataset.

## Get started

```bash
git clone https://github.com/Jaiharshan/AI-Powered-Cyber-Fraud-Detection.git
cd AI-Powered-Cyber-Fraud-Detection
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train_model.py          # creates model.pkl and vectorizer.pkl
streamlit run app.py
```

Run the tests with `python -m unittest discover -s tests -t .`

## Project layout

```text
app.py               the Streamlit app
utils.py             text and URL rules
train_model.py       trains the model and saves its scores
core/analysis.py     scoring and batch scans
core/incidents.py    incident queue
dataset/             training messages
artifacts/           saved model scores
```

Built with Python, Streamlit, scikit-learn and pandas.

## Security notes

- There is no login. The app listens on `127.0.0.1` only, so do not expose it to a network.
- CSV downloads escape cells that a spreadsheet would otherwise run as formulas.
- `model.pkl` and `vectorizer.pkl` are pickle files, which can run code when loaded. Only use files you trained or trust.

## License

See [LICENSE](LICENSE).
