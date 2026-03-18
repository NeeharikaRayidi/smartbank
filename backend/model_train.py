import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
import pickle
import os

print("Step 1: Loading dataset...")

# Download dataset from: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
# Place creditcard.csv in the backend/ folder
df = pd.read_csv("creditcard.csv")

print(f"Dataset loaded: {df.shape[0]} transactions, {df.shape[1]} features")
print(f"Fraud cases: {df['Class'].sum()} ({df['Class'].mean()*100:.2f}%)")

print("\nStep 2: Preprocessing...")

# Features: all columns except 'Class' (label) and 'Time'
X = df.drop(columns=["Class", "Time"])
y = df["Class"]

# Normalize the 'Amount' column
scaler = StandardScaler()
X["Amount"] = scaler.fit_transform(X[["Amount"]])

print("Step 3: Training Isolation Forest model...")

# Train only on normal transactions (unsupervised anomaly detection)
X_normal = X[y == 0]

model = IsolationForest(
    n_estimators=100,
    contamination=0.002,  # ~0.2% fraud rate in dataset
    random_state=42,
    n_jobs=-1
)

model.fit(X_normal)

print("Step 4: Evaluating model...")

# Predict on full dataset
# IsolationForest returns: -1 = anomaly (fraud), 1 = normal
preds_raw = model.predict(X)
preds = [1 if p == -1 else 0 for p in preds_raw]

print("\nClassification Report:")
print(classification_report(y, preds, target_names=["Normal", "Fraud"]))

print("Confusion Matrix:")
print(confusion_matrix(y, preds))

print("\nStep 5: Saving model and scaler...")

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

# Save feature column names for API use
feature_cols = X.columns.tolist()
with open("features.pkl", "wb") as f:
    pickle.dump(feature_cols, f)

print("\nModel saved as model.pkl")
print("Scaler saved as scaler.pkl")
print("Features saved as features.pkl")
print("\nTraining complete!")
