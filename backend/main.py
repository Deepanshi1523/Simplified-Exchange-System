from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models, database
from .routes import users, orders, trades, instruments

app = FastAPI(title="Simplified Exchange System")

# CORS for Next.js dev
origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
models.Base.metadata.create_all(bind=database.engine)

# Routers
app.include_router(users.router)
app.include_router(orders.router)
app.include_router(trades.router)
app.include_router(instruments.router)

@app.get("/")
def root():
    return {"ok": True, "service": "exchange-backend"}
