from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import Base, engine
from backend.routers import kedb, incidents, search, imports

Base.metadata.create_all(bind=engine)

app = FastAPI(title="KEDB Assistant", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(kedb.router)
app.include_router(incidents.router)
app.include_router(imports.router)


@app.get("/health")
def health():
    return {"status": "ok"}
