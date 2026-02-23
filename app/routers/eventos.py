from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app import models, schemas

router = APIRouter()


# -------------------------------------------------
# EVENTOS
# -------------------------------------------------

@router.get("/", response_model=list[schemas.EventoRespuesta])
def listar_eventos(db: Session = Depends(get_db)):
    return db.query(models.Evento).all()


@router.post("/", response_model=schemas.EventoRespuesta)
def crear_evento(evento: schemas.EventoCrear, db: Session = Depends(get_db)):

    # Crear evento
    nuevo_evento = models.Evento(
        nombre=evento.nombre,
        descripcion=evento.descripcion
    )

    db.add(nuevo_evento)
    db.commit()
    db.refresh(nuevo_evento)

    # 🔥 Crear salida automática para este evento
    nueva_salida = models.SalidaBodega(
        descripcion=f"Recurso Fisico - {nuevo_evento.nombre}",
        fecha=datetime.utcnow(),
        evento_id=nuevo_evento.id
    )

    db.add(nueva_salida)
    db.commit()

    return nuevo_evento


# -------------------------------------------------
# LISTAR SALIDAS (para dropdown frontend)
# -------------------------------------------------

@router.get("/salidas")
def listar_salidas(db: Session = Depends(get_db)):
    return db.query(models.SalidaBodega).all()


# -------------------------------------------------
# AGREGAR ITEM A SALIDA
# -------------------------------------------------

@router.post("/agregar-item-a-salida")
def agregar_item_a_salida(
    salida_id: int,
    item_id: int,
    db: Session = Depends(get_db)
):

    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item_id)\
        .first()

    if not item:
        raise HTTPException(status_code=404, detail="Unidad no encontrada")

    if item.estado != "Disponible en bodega":
        raise HTTPException(
            status_code=400,
            detail="La unidad no está disponible"
        )

    salida = db.query(models.SalidaBodega)\
        .filter(models.SalidaBodega.id == salida_id)\
        .first()

    if not salida:
        raise HTTPException(status_code=404, detail="Salida de bodega no encontrada")

    # 🔥 AQUÍ se guarda la fecha REAL
    relacion = models.SalidaBodegaItem(
        salida_id=salida_id,
        item_id=item_id,
        fecha_salida=datetime.utcnow()
    )

    db.add(relacion)

    item.estado = "Enviado a evento"

    db.commit()

    return {"message": "Unidad agregada a salida de bodega correctamente"}

# -------------------------------------------------
# ASIGNAR ITEM A EVENTO
# -------------------------------------------------

@router.post("/asignar-item", response_model=schemas.UsoItemEventoRespuesta)
def asignar_item_evento(
    uso: schemas.UsoItemEventoCrear,
    db: Session = Depends(get_db)
):

    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == uso.item_id)\
        .first()

    if not item:
        raise HTTPException(status_code=404, detail="Unidad no encontrada")

    if item.estado != "Enviado a evento":
        raise HTTPException(
            status_code=400,
            detail="La unidad debe salir de bodega antes de asignarse"
        )

    # Validar que pertenezca a la salida del evento
    salida_item = db.query(models.SalidaBodegaItem)\
        .join(models.SalidaBodega,
              models.SalidaBodega.id == models.SalidaBodegaItem.salida_id)\
        .filter(
            models.SalidaBodegaItem.item_id == uso.item_id,
            models.SalidaBodega.evento_id == uso.evento_id
        )\
        .first()

    if not salida_item:
        raise HTTPException(
            status_code=400,
            detail="Esta unidad no pertenece a la salida del evento"
        )

    # Validar que no esté en uso actualmente
    uso_activo = db.query(models.UsoItemEvento)\
        .filter(
            models.UsoItemEvento.item_id == uso.item_id,
            models.UsoItemEvento.fecha_liberado == None
        )\
        .first()

    if uso_activo:
        raise HTTPException(
            status_code=400,
            detail="La unidad ya está en uso"
        )

    nuevo = models.UsoItemEvento(
        item_id=uso.item_id,
        evento_id=uso.evento_id,
        fecha_asignado=datetime.utcnow(),
        nombre_recibe=uso.nombre_recibe,
        cedula_recibe=uso.cedula_recibe,
        celular_recibe=uso.celular_recibe,
        cargo_recibe=uso.cargo_recibe
    )

    item.estado = "En uso en evento"

    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return nuevo


# -------------------------------------------------
# LIBERAR ITEM
# -------------------------------------------------

@router.post("/liberar-item/{item_id}")
def liberar_item(item_id: int, db: Session = Depends(get_db)):

    uso = db.query(models.UsoItemEvento)\
        .filter(
            models.UsoItemEvento.item_id == item_id,
            models.UsoItemEvento.fecha_liberado == None
        )\
        .first()

    if not uso:
        raise HTTPException(
            status_code=400,
            detail="La unidad no está asignada actualmente"
        )

    uso.fecha_liberado = datetime.utcnow()

    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item_id)\
        .first()

    item.estado = "Enviado a evento"

    db.commit()
    db.refresh(uso)

    return uso


# -------------------------------------------------
# DEVOLVER ITEM A BODEGA
# -------------------------------------------------

@router.post("/devolver-item/{item_id}")
def devolver_item(item_id: int, db: Session = Depends(get_db)):

    item = db.query(models.ItemRecurso)\
        .filter(models.ItemRecurso.id == item_id)\
        .first()

    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")

    if item.estado not in ["Enviado a evento"]:
        raise HTTPException(
            status_code=400,
            detail="El item no puede devolverse en su estado actual"
        )

    item.estado = "Disponible en bodega"

    db.commit()

    return {"message": "Item devuelto a bodega correctamente"}


# -------------------------------------------------
# RECURSOS DE EVENTO
# -------------------------------------------------

@router.get("/{evento_id}/recursos")
def recursos_evento(evento_id: int, db: Session = Depends(get_db)):

    evento = db.query(models.Evento)\
        .filter(models.Evento.id == evento_id)\
        .first()

    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    usos = db.query(models.UsoItemEvento)\
        .filter(models.UsoItemEvento.evento_id == evento_id)\
        .all()

    return usos