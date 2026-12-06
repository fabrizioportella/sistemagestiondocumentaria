from src.classification import train_classifier, classify_text
from src.prioritization import train_prioritizer, predict_priority


def test_classifier_training_metrics():
    _, metrics = train_classifier(test_size=0.25, random_state=42)
    assert 0 <= metrics["accuracy"] <= 1
    assert 0 <= metrics["precision"] <= 1
    assert 0 <= metrics["recall"] <= 1
    assert 0 <= metrics["f1"] <= 1


def test_classifier_prediction():
    category, confidence, _ = classify_text("licencia de funcionamiento para tienda")
    assert category in [
        "Licencias de funcionamiento",
        "Catastro y certificados de posesión",
        "Administración tributaria",
        "Atención ciudadana",
        "Recursos humanos",
        "Otros trámites",
    ]
    assert 0 <= confidence <= 1


def test_prioritizer_training_metrics():
    _, metrics = train_prioritizer(test_size=0.25, random_state=42)
    assert 0 <= metrics["accuracy"] <= 1
    assert len(metrics["confusion_matrix"]) == 3


def test_priority_prediction_probabilities():
    pred, probs, _ = predict_priority(20, "Pago de impuesto", 5, "Alta", 12)
    assert pred in ["Prioridad baja", "Prioridad media", "Prioridad alta"]
    assert abs(sum(probs.values()) - 1) < 0.001
