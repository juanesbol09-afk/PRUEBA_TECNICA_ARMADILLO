from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from fastapi import HTTPException
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=list[schemas.SalidaBodegaRespuesta])
def listar_salidas(db: Session = Depends(get_db)):
    return db.query(models.SalidaBodega).all()


@router.post("/", response_model=schemas.SalidaBodegaRespuesta)
def crear_salida(salida: schemas.SalidaBodegaCrear, db: Session = Depends(get_db)):
    nueva = models.SalidaBodega(**salida.dict())
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva


@router.post("/item", response_model=schemas.SalidaBodegaItemRespuesta)
def agregar_item_a_salida(item: schemas.SalidaBodegaItemCrear, db: Session = Depends(get_db)):

    item_db = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item.item_id)\
        .first()

    if not item_db:
        raise HTTPException(status_code=404, detail="Unidad no encontrada")

    # 🔴 VALIDACIÓN: solo puede salir si está disponible
    if item_db.estado != "Disponible en bodega":
        raise HTTPException(
            status_code=400,
            detail="La unidad no está disponible para salida"
        )

    nuevo = models.SalidaBodegaItem(**item.dict())

    item_db.estado = "Enviado a evento"

    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return nuevo

@router.get("/{salida_id}/items")
def listar_items_salida(salida_id: int, db: Session = Depends(get_db)):
    salida = db.query(models.SalidaBodega)\
        .filter(models.SalidaBodega.id == salida_id)\
        .first()

    if not salida:
        raise HTTPException(status_code=404, detail="Salida de bodega no encontrada")

    items = db.query(models.SalidaBodegaItem)\
        .filter(models.SalidaBodegaItem.salida_id == salida_id)\
        .all()

    return items

@router.post("/devolucion/{item_id}")
def registrar_devolucion(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item_id)\
        .first()

    if not item:
        raise HTTPException(status_code=404, detail="Unidad no encontrada")

    if item.estado == "Disponible en bodega":
        raise HTTPException(status_code=400, detail="La unidad ya está en bodega")

    devolucion = models.DevolucionItem(
        item_id=item_id,
        fecha_devolucion=datetime.utcnow()
    )

    item.estado = "Disponible en bodega"

    db.add(devolucion)
    db.commit()
    db.refresh(devolucion)

    return devolucion

@router.get("/{salida_id}/detalle")
def detalle_salida(salida_id: int, db: Session = Depends(get_db)):
    salida = db.query(models.SalidaBodega)\
        .filter(models.SalidaBodega.id == salida_id)\
        .first()

    if not salida:
        raise HTTPException(status_code=404, detail="Salida de bodega no encontrada")

    items_salida = db.query(models.SalidaBodegaItem)\
        .filter(models.SalidaBodegaItem.salida_id == salida_id)\
        .all()

    resultado = []

    for registro in items_salida:
        item = db.query(models.ItemRecurso)\
            .filter(models.ItemRecurso.id == registro.item_id)\
            .first()

        usos = db.query(models.UsoItemEvento)\
            .filter(models.UsoItemEvento.item_id == item.id)\
            .all()

        devoluciones = db.query(models.DevolucionItem)\
            .filter(models.DevolucionItem.item_id == item.id)\
            .all()

        resultado.append({
            "item": item,
            "usos": usos,
            "devoluciones": devoluciones
        })

    return {
        "salida": salida,
        "items_detalle": resultado
    }