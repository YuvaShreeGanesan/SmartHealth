from fastapi import FastAPI

app=FastAPI()

@app.get("/")
def home():
    return {"message" :"SmartHealth backend is running correctly"}