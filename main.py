

from fastapi import FastAPI
from db import get_dashboard

app = FastAPI()

@app.get("/dashboard")
def dashboard():

   return  get_dashboard()