# SIGDTM

SIGDTM — Sistema Inteligente de Gestión Documental y Trámites Municipales — es una aplicación web desarrollada para la Municipalidad Provincial de Yau como parte del curso Taller de Desarrollo de Aplicaciones con Machine Learning de SENATI.

## Problema y objetivos

El sistema busca reducir el registro manual, mejorar el seguimiento de trámites, detectar documentos incompletos y apoyar la priorización administrativa y la revisión de currículos sin sustituir la decisión humana.

## Funcionalidades

- Dashboard administrativo con indicadores reales de SQLite.
- CRUD de trámites y generación automática de códigos.
- Clasificación textual con TF-IDF y Multinomial Naive Bayes.
- Priorización con Random Forest y probabilidades por categoría.
- Validación documental de campos, duplicados, fechas y archivos PDF.
- Historial interno de notificaciones.
- Convocatorias y análisis objetivo de currículos en PDF.
- Métricas de modelos, matrices de confusión y datos sintéticos reproducibles.

## Tecnologías

Python 3.12 compatible, Streamlit, Pandas, NumPy, Scikit-learn, Plotly, Joblib, SQLite, Pytest y PyPDF2.

## Arquitectura

- `app.py`: aplicación principal y dashboard.
- `pages/`: módulos visuales de Streamlit.
- `database/`: esquema SQL y acceso a SQLite.
- `src/`: clasificación, priorización, validación, notificaciones y análisis de currículos.
- `models/`: modelos serializados.
- `tests/`: pruebas automatizadas con Pytest.
- `data/`: datos sintéticos y base local excluida de Git.

## Instalación

```bash
cd /Users/smkrlg/Documents/trabajos_senati/entregable_ml
/opt/homebrew/bin/python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Ejecución

```bash
python -m streamlit run app.py
```

Acceda a `http://localhost:8501`.

## Pruebas

```bash
python -m pytest -q
```

## Resultados reales obtenidos

- Suite ejecutada: **10 pruebas aprobadas**.
- Clasificador sintético: Accuracy **25.00%**, Precision ponderada **9.375%**, Recall ponderado **25.00%** y F1 ponderado **13.33%** sobre 8 ejemplos de prueba y 22 de entrenamiento.
- Prioritizador sintético: Accuracy **82.00%**, Precision ponderada **82.91%**, Recall ponderado **82.00%** y F1 ponderado **81.83%** sobre 150 ejemplos de prueba y 450 de entrenamiento.

Estas cifras corresponden a datasets sintéticos pequeños y reproducibles; no representan un rendimiento esperado con datos municipales reales.

## Publicación en GitHub

1. Cree un repositorio nuevo en GitHub sin inicializar README.
2. En la raíz del proyecto ejecuta:

```bash
git init
git add .
git commit -m "Implementar SIGDTM"
git branch -M main
git remote add origin https://github.com/USUARIO/REPOSITORIO.git
git push -u origin main
```

El archivo `.gitignore` excluye la base local, entornos virtuales, cachés, credenciales y capturas personales.

## Modelos

El clasificador usa `TfidfVectorizer` con `MultinomialNB`. El modelo de priorización usa `RandomForestClassifier` sobre antigüedad, tipo, tiempo restante, urgencia e historial de retrasos del área.

Los modelos se entrenan con datos sintéticos, se evalúan con separación entrenamiento/prueba y se guardan en `models/`. Las métricas mostradas provienen de los conjuntos reales de prueba ejecutados por la aplicación.

## Seguridad y privacidad

- Consultas SQL parametrizadas.
- Datos de demostración ficticios.
- Validación y nombres seguros para archivos.
- Archivos organizados por código de trámite.
- Sin envío de correo o SMS reales.
- El puntaje de currículos excluye edad, sexo, religión y otros atributos sensibles.
- Se recomienda cifrado, controles de acceso de nivel institucional y respaldo antes de usar datos personales reales conforme a la Ley N.º 29733 y su reglamento.

## Limitaciones

Los modelos utilizan conjuntos sintéticos y no representan validez predictiva municipal real. OCR/Tesseract no es obligatorio y el análisis de currículos depende de que el PDF sea legible. El OCR no se consideró para no incorporar dependencias innecesarias.

## Evidencias

Los archivos reales obtenidos al ejecutar la aplicación deben colocarse en `evidencias/`. Actualmente la carpeta no contiene capturas simuladas.
