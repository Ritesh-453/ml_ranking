from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

MODEL_PATH = "models/grievance_classifier/large_model"

app = FastAPI(title="Grievance Urgency ML API")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)

labels = {
    0: "LOW",
    1: "MEDIUM",
    2: "HIGH",
    3: "CRITICAL"
}


class GrievanceRequest(BaseModel):
    grievance: str


@app.get("/")
def root():
    return {"message": "Grievance Urgency ML API is running"}


@app.post("/predict")
def predict(request: GrievanceRequest):
    inputs = tokenizer(
        request.grievance,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = torch.softmax(outputs.logits, dim=1)
    predicted_class = torch.argmax(probabilities, dim=1).item()
    confidence = probabilities[0][predicted_class].item()

    return {
        "grievance": request.grievance,
        "urgency": labels[predicted_class],
        "confidence": round(confidence * 100, 2)
    }
