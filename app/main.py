from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from app.database import Base, engine
from app.routers import recursos, eventos, bodega


Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sistema de Control de Recursos")

app.include_router(recursos.router, prefix="/recursos", tags=["Recursos"])
app.include_router(eventos.router, prefix="/eventos", tags=["Eventos"])
app.include_router(bodega.router, prefix="/bodega", tags=["Bodega"])


@app.get("/")
def root():
    return RedirectResponse(url="/docs")