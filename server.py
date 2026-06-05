import os
import pickle
import numpy as np
import pandas as pd
import io
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

app = FastAPI(title="Fraud Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_BILSTM_PATH = os.path.join("model_files", "fraud_detection_bilstm.h5")
MODEL_CNN_PATH = os.path.join("model_files", "fraud_detection_cnn.h5")
TOKENIZER_PATH = os.path.join("model_files", "tokenizer.pkl")

print("Loading models and tokenizer...")
try:
    # Handle version mismatch (Keras 3 saved file vs TF 2.15 environment)
    # by using compile=False which skips loading the optimizer config 
    # and custom objects which often break.
    model_bilstm = load_model(MODEL_BILSTM_PATH, compile=False)
    model_cnn = load_model(MODEL_CNN_PATH, compile=False)
    
    with open(TOKENIZER_PATH, "rb") as f:
        tokenizer = pickle.load(f)
    print("Models and tokenizer loaded successfully.")
    
except Exception as e:
    print(f"Error loading models or tokenizer: {e}")
    model_bilstm = None
    model_cnn = None
    tokenizer = None


class PredictRequest(BaseModel):
    job_text: str

@app.post("/predict")
async def predict_fraud(request: PredictRequest):
    global model_bilstm, model_cnn, tokenizer
    if model_bilstm is None or model_cnn is None or tokenizer is None:
        return {"error": "Models or tokenizer not loaded properly."}
    
    try:
        # Preprocess the text
        sequences = tokenizer.texts_to_sequences([request.job_text])
        padded_sequence = pad_sequences(
            sequences, 
            maxlen=300, 
            padding='post', 
            truncating='post'
        )
        
        # Predict fraud probability
        pred_bilstm = model_bilstm.predict(padded_sequence)
        pred_cnn = model_cnn.predict(padded_sequence)
        
        # Extract probability scalar
        prob_bilstm = float(pred_bilstm[0][0])
        prob_cnn = float(pred_cnn[0][0])
        
        # Ensemble probability
        prob_ensemble = (prob_bilstm + prob_cnn) / 2
        label_ensemble = "Fraudulent" if prob_ensemble > 0.5 else "Real"
        
        return {
            "fraud_probability": prob_ensemble,
            "label": label_ensemble,
            "confidence": f"{prob_ensemble * 100:.2f}%"
        }
        
    except Exception as e:
        print(f"Prediction error: {e}")
        return {"error": f"Prediction failed: {str(e)}"}

@app.post("/predict_bulk")
async def predict_bulk_fraud(file: UploadFile = File(...)):
    global model_bilstm, model_cnn, tokenizer
    if model_bilstm is None or model_cnn is None or tokenizer is None:
        return {"error": "Models or tokenizer not loaded properly."}
    
    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        
        # Try to find a text column
        text_cols = [col for col in df.columns if col.lower() in ['job_text', 'description', 'text']]
        if not text_cols:
            return {"error": "Could not find 'description' or 'job_text' column in the CSV."}
        
        col_name = text_cols[0]
        # Fill NaN values with empty strings
        texts = df[col_name].fillna("").astype(str).tolist()
        
        # Preprocess bulk
        sequences = tokenizer.texts_to_sequences(texts)
        padded_sequences = pad_sequences(
            sequences, 
            maxlen=300, 
            padding='post', 
            truncating='post'
        )
        
        # Predict all
        pred_bilstm = model_bilstm.predict(padded_sequences)
        pred_cnn = model_cnn.predict(padded_sequences)
        
        results = []
        for text, pb, pc in zip(texts, pred_bilstm, pred_cnn):
            prob_b = float(pb[0])
            prob_c = float(pc[0])
            prob_ensemble = (prob_b + prob_c) / 2
            # Store snippet (first 100 chars) to display in UI
            snippet = text[:100].replace('\r', ' ').replace('\n', ' ')
            results.append({"snippet": snippet, "prob": prob_ensemble})
            
        return {"results": results}
        
    except Exception as e:
        print(f"Bulk prediction error: {e}")
        return {"error": f"Bulk processing failed: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
