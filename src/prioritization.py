from pathlib import Path
import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "prioritizer.pkl"
PRIORITIES = ["Prioridad baja", "Prioridad media", "Prioridad alta"]


def build_synthetic_records():
    rows = []
    tipos = [
        "Licencia de funcionamiento", "Certificado catastral", "Pago de impuesto",
        "Atención ciudadana", "Convocatoria de personal", "Mesa de partes",
    ]
    urgencias = ["Alta", "Media", "Baja"]
    import random
    random.seed(42)
    for i in range(600):
        tipo = random.choice(tipos)
        urgencia = random.choice(urgencias)
        antiguedad = random.randint(0, 60)
        tiempo_restante = random.randint(-15, 45)
        retraso_area = random.randint(0, 30)
        score = 0.45 * (urgencia == "Alta") + 0.22 * (urgencia == "Media")
        score += 0.025 * antiguedad + 0.025 * retraso_area
        score -= 0.018 * tiempo_restante
        if tipo in ("Certificado catastral", "Pago de impuesto"):
            score += 0.12
        if score >= 1.20:
            priority = "Prioridad alta"
        elif score >= 0.65:
            priority = "Prioridad media"
        else:
            priority = "Prioridad baja"
        rows.append({
            "antiguedad": antiguedad,
            "tipo": tipo,
            "tiempo_restante": tiempo_restante,
            "urgencia": urgencia,
            "retraso_area": retraso_area,
            "priority": priority,
        })
    return rows


def train_prioritizer(test_size=0.25, random_state=42):
    rows = build_synthetic_records()
    X = [
        [r["antiguedad"], r["tipo"], r["tiempo_restante"], r["urgencia"], r["retraso_area"]]
        for r in rows
    ]
    y = [r["priority"] for r in rows]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", "passthrough", [0, 2, 4]),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), [1, 3]),
        ]
    )
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(
            n_estimators=120, random_state=random_state, class_weight="balanced"
        )),
    ])
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test, predictions, average="weighted", zero_division=0
    )
    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "labels": PRIORITIES,
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=PRIORITIES).tolist(),
        "test_size": len(y_test),
        "train_size": len(X_train),
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "metrics": metrics}, MODEL_PATH)
    return model, metrics


def load_prioritizer(retrain=False):
    if retrain or not MODEL_PATH.exists():
        model, metrics = train_prioritizer()
        return model, metrics
    payload = joblib.load(MODEL_PATH)
    return payload["model"], payload["metrics"]


def predict_priority(antiguedad, tipo, tiempo_restante, urgencia, retraso_area):
    model, metrics = load_prioritizer()
    features = [[antiguedad, tipo, tiempo_restante, urgencia, retraso_area]]
    prediction = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]
    distribution = {
        label: float(probabilities[i])
        for i, label in enumerate(model.classes_)
    }
    return prediction, distribution, metrics
