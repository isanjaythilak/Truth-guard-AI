# AI Fake News Detector

A beginner-friendly Flask, SQLite, HTML, CSS, JavaScript, and Scikit-learn project.

## Setup

```bash
cd "/Users/sanjaythilak4012/Documents/CODE/fake news corrector"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python model.py --train
python app.py
```

Open <http://127.0.0.1:5050> in your browser.

## Cross-platform application options

### macOS and Linux

```bash
chmod +x run.sh
./run.sh
```

### Windows

Double-click `run.bat` or run it from Command Prompt.

### Install as a desktop app

Open the app in Chrome or Edge, then select **Install App**. This creates a standalone,
platform-independent Progressive Web App that works on Windows, macOS, Linux, Android,
and iOS (where supported).

### Docker

```bash
docker compose up --build
```

Then open <http://127.0.0.1:5050>.

## Files

- `app.py`: Flask API and web routes.
- `index.html`: Homepage and result dashboard.
- `style.css`: Responsive visual design.
- `script.js`: Frontend API calls and history rendering.
- `model.py`: Dataset training and prediction logic.
- `database.py`: SQLite setup and history operations.
- `dataset/news_dataset.csv`: Sample training data.
- `requirements.txt`: Python dependencies.

## Model training

The included dataset contains labeled `real` and `fake` examples. Retrain it with:

```bash
python model.py --train
```

This creates `news_model.pkl`, which Flask loads automatically on startup. Without a trained model,
the app uses a clearly labeled rule-based fallback.

## API endpoints

- `POST /api/analyse`: Analyse text.
- `GET /api/history`: Return recent analyses.
- `DELETE /api/history`: Clear all saved analyses.
- `GET /api/news?category=News`: Return live RSS articles for a module.

AI predictions are not proof of truth or falsity. Verify important claims with trusted sources.
