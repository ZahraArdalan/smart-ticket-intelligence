
from pathlib import Path
import joblib


# Find the project's models directory
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


# Load models once when the service starts
category_model = joblib.load(
    MODEL_DIR / "ticket_category_model.joblib"
)

priority_model = joblib.load(
    MODEL_DIR / "ticket_priority_model.joblib"
)


def predict_ticket(subject: str, description: str):
    ticket_text = f"{subject.strip()} {description.strip()}"

    category = category_model.predict([ticket_text])[0]
    priority = priority_model.predict([ticket_text])[0]

    return {
        "category": str(category),
        "priority": str(priority)
    }
