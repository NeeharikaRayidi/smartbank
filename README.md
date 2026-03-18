# SmartBank — AI-Powered Fraud Detection Platform

A full-stack fraud detection system using Machine Learning, REST API, and React dashboard.

## Tech Stack
- **ML Model:** Isolation Forest (Scikit-learn) trained on 284k real transactions
- **Backend:** Python + Flask REST API
- **Database:** SQLite
- **Frontend:** React + Chart.js

## Features
- Real-time fraud risk scoring (0–100) per transaction
- Rule-based alert engine (5 business rules)
- Transaction dashboard with live charts
- Alert levels: SAFE / LOW / MEDIUM / HIGH
- Batch simulation for demo

## Setup

### 1. Download Dataset
Download from: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud  
Place `creditcard.csv` in the `backend/` folder.

### 2. Backend
```bash
cd backend
pip install -r requirements.txt
python model_train.py      # Train and save the model (~2 mins)
python app.py              # Start Flask API on port 5000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev                # Start React app on port 5173
```

### 4. Open
Visit http://localhost:5173 and click **Simulate Transactions** to see it in action.

## ML Model
- Algorithm: Isolation Forest (unsupervised anomaly detection)
- Trained on: 284,807 transactions (492 fraud cases)
- Approach: Trained only on normal transactions, flags outliers as fraud

## Architecture
```
Dataset → Data Processing → Isolation Forest Model → model.pkl
                                                          ↓
React Dashboard ← Flask REST API ← Rule Engine + Risk Scorer
                       ↓
                   SQLite DB
```

## API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/health | GET | API status |
| /api/predict | POST | Predict single transaction |
| /api/simulate | POST | Simulate batch transactions |
| /api/transactions | GET | Recent transactions |
| /api/stats | GET | Dashboard statistics |
| /api/alerts | GET | Recent alerts |
