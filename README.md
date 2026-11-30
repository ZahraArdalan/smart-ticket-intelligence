
# Smart Ticket Intelligence System

An AI-powered IT support ticket classification and priority prediction system built with Python and Machine Learning.

``link Demo:https://smart-ticket-intelligence-7veufhr2d8pbjw2w4kxalz.streamlit.app/

## Features

- Automatic IT ticket category classification
- Ticket priority prediction
- Suggested troubleshooting actions
- Interactive dashboard
- Ticket history
- Model performance visualization
- Light and dark themes

## Technologies

- Python
- Pandas
- Scikit-learn
- TF-IDF
- Linear Support Vector Machine (SVM)
- Streamlit
- Plotly

## Machine Learning Models

Two machine learning models are used:

1. Ticket Category Classification
2. Ticket Priority Prediction

## Project Structure

```text
smart-ticket-intelligence/
├── app/
│   └── streamlit_app.py
├── data/
│   └── train-00000-of-00001.parquet
├── models/
│   ├── ticket_category_model.joblib
│   └── ticket_priority_model.joblib
├── notebooks/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart-ticket-intelligence

python -m venv .venv
```

Activate the environment:

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app/streamlit_app.py
```

## Model Evaluation

The current validation results are:

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Category Classification | 93% | 92% |
| Priority Prediction | 68.45% | 68.51% |

These metrics are based on the validation dataset.

## Dataset

Dataset: IT Ticket Triage from Hugging Face.

## Future Improvements

- Improve priority prediction
- Add more advanced NLP techniques
- Add user authentication
- Integrate an AI-powered ticket assistant
