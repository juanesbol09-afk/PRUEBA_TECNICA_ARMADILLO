from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from fastapi import HTTPException

router = APIRouter()


@router.get("/", response_model=list[schemas.RecursoRespuesta])
def listar_recursos(db: Session = Depends(get_db)):
    return db.query(models.Recurso).all()


@router.post("/", response_model=schemas.RecursoRespuesta)
def crear_recurso(recurso: schemas.RecursoCrear, db: Session = Depends(get_db)):
    nuevo = models.Recurso(**recurso.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@router.get("/items", response_model=list[schemas.ItemRecursoRespuesta])
def listar_items(db: Session = Depends(get_db)):
    return db.query(models.ItemRecurso).all()


@router.post("/items", response_model=schemas.ItemRecursoRespuesta)
def crear_item(item: schemas.ItemRecursoCrear, db: Session = Depends(get_db)):
    nuevo = models.ItemRecurso(**item.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@router.get("/items/{item_id}/historial")
def historial_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item_id)\
        .first()

    if not item:
        raise HTTPException(status_code=404, detail="Unidad no encontrada")

    usos = db.query(models.UsoItemEvento)\
        .filter(models.UsoItemEvento.item_id == item_id)\
        .all()

    devoluciones = db.query(models.DevolucionItem)\
        .filter(models.DevolucionItem.item_id == item_id)\
        .all()

    return {
        "item": item,
        "usos_eventos": usos,
        "devoluciones": devoluciones
    }

@router.get("/items/{item_id}/trazabilidad")
def trazabilidad_completa(item_id: int, db: Session = Depends(get_db)):

    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item_id)\
        .first()

    if not item:
        raise HTTPException(status_code=404, detail="Unidad no encontrada")

    recurso = db.query(models.Recurso)\
        .filter(models.Recurso.id == item.recurso_id)\
        .first()

    timeline = []

    # ---------------- SALIDAS REALES (fecha_salida) ----------------
    salidas = db.query(models.SalidaBodegaItem)\
        .filter(models.SalidaBodegaItem.item_id == item_id)\
        .all()

    for salida_item in salidas:
        if salida_item.fecha_salida:
            timeline.append({
                "tipo": "salida_bodega",
                "fecha": salida_item.fecha_salida
            })

    # ---------------- USOS EN EVENTOS ----------------
    usos = db.query(models.UsoItemEvento)\
        .filter(models.UsoItemEvento.item_id == item_id)\
        .all()

    for uso in usos:

        evento = db.query(models.Evento)\
            .filter(models.Evento.id == uso.evento_id)\
            .first()

        # 🟡 Asignación
        if uso.fecha_asignado:
            timeline.append({
                "tipo": "asignado_evento",
                "evento_id": uso.evento_id,
                "evento_nombre": evento.nombre if evento else None,
                "fecha": uso.fecha_asignado,
                "nombre_recibe": uso.nombre_recibe,
                "cedula_recibe": uso.cedula_recibe,
                "celular_recibe": uso.celular_recibe,
                "cargo_recibe": uso.cargo_recibe
            })

        # 🟠 Liberación
        if uso.fecha_liberado:
            timeline.append({
                "tipo": "liberado_evento",
                "evento_id": uso.evento_id,
                "evento_nombre": evento.nombre if evento else None,
                "fecha": uso.fecha_liberado
            })

    # ---------------- DEVOLUCIONES ----------------
    devoluciones = db.query(models.DevolucionItem)\
        .filter(models.DevolucionItem.item_id == item_id)\
        .all()

    for devolucion in devoluciones:
        if devolucion.fecha_devolucion:
            timeline.append({
                "tipo": "devolucion_bodega",
                "fecha": devolucion.fecha_devolucion
            })

    # ---------------- ORDEN CRONOLÓGICO ----------------
    timeline = [t for t in timeline if t.get("fecha") is not None]
    timeline.sort(key=lambda x: x["fecha"])

    # ---------------- CONSTRUCCIÓN DE CICLOS ----------------
    ciclos = []
    ciclo_actual = {
        "salida": None,
        "movimientos": []
    }

    for evento in timeline:

        # 🟢 SALIDA
        if evento["tipo"] == "salida_bodega":

            # Si ya había movimientos → cerrar ciclo
            if ciclo_actual["salida"] or ciclo_actual["movimientos"]:
                ciclos.append(ciclo_actual)
                ciclo_actual = {
                    "salida": None,
                    "movimientos": []
                }

            ciclo_actual["salida"] = evento

        else:
            # Todo lo demás pertenece al ciclo actual
            ciclo_actual["movimientos"].append(evento)

            # Si es devolución → cerrar ciclo automáticamente
            if evento["tipo"] == "devolucion_bodega":
                ciclos.append(ciclo_actual)
                ciclo_actual = {
                    "salida": None,
                    "movimientos": []
                }

    # Agregar último ciclo si quedó abierto
    if ciclo_actual["salida"] or ciclo_actual["movimientos"]:
        ciclos.append(ciclo_actual)

    return {
        "categoria": recurso.nombre if recurso else None,
        "serial": item.serial,
        "estado_actual": item.estado,
        "ciclos": ciclos
    }