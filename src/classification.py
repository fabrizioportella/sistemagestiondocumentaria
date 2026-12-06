from pathlib import Path
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from src.preprocessing import limpiar_texto

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "classifier.pkl"

CATEGORIES = [
    "Licencias de funcionamiento",
    "Catastro y certificados de posesión",
    "Administración tributaria",
    "Atención ciudadana",
    "Recursos humanos",
    "Otros trámites",
]

SYNTHETIC_DATA = {
    "Licencias de funcionamiento": [
        "Solicito licencia de funcionamiento para mi tienda",
        "Requisitos para apertura de negocio local",
        "Renovacion de licencia municipal comercial",
        "Autorizacion sanitaria y licencia de establecimiento",
        "Inscripcion de actividad economica para funcionamiento",
    ],
    "Catastro y certificados de posesión": [
        "Necesito certificado catastral de mi propiedad",
        "Solicitud de posesion de terreno municipal",
        "Revision de linderos y plano catastral",
        "Certificado de posesion legal del predio",
        "Actualizacion de datos del catastro",
    ],
    "Administración tributaria": [
        "Consulta sobre deuda de arbitrios municipales",
        "Solicitud de fraccionamiento de impuesto predial",
        "Pago de licencia y tasa municipal",
        "Rectificacion de valor del impuesto tributario",
        "Certificado de no adeudo municipal",
    ],
    "Atención ciudadana": [
        "Reporte de basura acumulada en la calle",
        "Solicitud de mantenimiento de alumbrado publico",
        "Reclamo por ruido y seguridad vecinal",
        "Bache o daño en la via publica",
        "Solicitud de ayuda para limpieza del barrio",
    ],
    "Recursos humanos": [
        "Consulta sobre convocatoria de personal",
        "Requisitos para postular a plaza municipal",
        "Solicitud de certificado laboral municipal",
        "Informacion sobre proceso de seleccion de personal",
        "Vacante administrativa para recursos humanos",
    ],
    "Otros trámites": [
        "Presentacion de escrito ante mesa de partes",
        "Solicitud general dirigida a la municipalidad",
        "Consulta administrativa sin categoria definida",
        "Presentacion de documento para expediente",
        "Tramite diverso ante la entidad municipal",
    ],
}


def build_training_data():
    texts = []
    labels = []
    base_templates = []
    for category, examples in SYNTHETIC_DATA.items():
        for example in examples:
            base_templates.append((limpiar_texto(example), category))
    for text, label in base_templates:
        texts.append(text)
        labels.append(label)
    return texts, labels


def train_classifier(test_size=0.25, random_state=42):
    texts, labels = build_training_data()
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=test_size, random_state=random_state, stratify=labels
    )
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
        ("classifier", MultinomialNB(alpha=0.5)),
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
        "labels": sorted(set(labels)),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=sorted(set(labels))).tolist(),
        "test_size": len(y_test),
        "train_size": len(X_train),
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "metrics": metrics}, MODEL_PATH)
    return model, metrics


def load_classifier(retrain=False):
    if retrain or not MODEL_PATH.exists():
        model, metrics = train_classifier()
        return model, metrics
    payload = joblib.load(MODEL_PATH)
    return payload["model"], payload["metrics"]


def classify_text(text):
    model, metrics = load_classifier()
    cleaned = limpiar_texto(text)
    prediction = model.predict([cleaned])[0]
    probabilities = model.predict_proba([cleaned])[0]
    index = list(model.classes_).index(prediction)
    confidence = float(probabilities[index])
    return prediction, confidence, metrics
