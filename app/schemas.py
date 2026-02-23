from datetime import datetime
from pydantic import BaseModel, ConfigDict


# =====================================================
# ------------------ RECURSOS -------------------------
# =====================================================

class RecursoCrear(BaseModel):
    nombre: str
    descripcion: str | None = None


class RecursoRespuesta(RecursoCrear):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ------------------ ITEMS DE RECURSO ------------------

class ItemRecursoCrear(BaseModel):
    recurso_id: int
    serial: str
    estado: str = "Disponible en bodega"


class ItemRecursoRespuesta(ItemRecursoCrear):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =====================================================
# ------------------ EVENTOS --------------------------
# =====================================================

class EventoCrear(BaseModel):
    nombre: str
    descripcion: str | None = None


class EventoRespuesta(EventoCrear):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =====================================================
# -------- USO DE ITEM EN EVENTO (ASIGNACIÓN) --------
# =====================================================

class UsoItemEventoCrear(BaseModel):
    item_id: int
    evento_id: int

    nombre_recibe: str
    cedula_recibe: str
    celular_recibe: str
    cargo_recibe: str


class UsoItemEventoRespuesta(BaseModel):
    id: int
    item_id: int
    evento_id: int

    fecha_asignado: datetime
    fecha_liberado: datetime | None = None

    nombre_recibe: str | None = None
    cedula_recibe: str | None = None
    celular_recibe: str | None = None
    cargo_recibe: str | None = None

    model_config = ConfigDict(from_attributes=True)


# =====================================================
# ------------------ BODEGA ---------------------------
# =====================================================

class SalidaBodegaCrear(BaseModel):
    descripcion: str

class SalidaBodegaRespuesta(BaseModel):
    id: int
    descripcion: str
    fecha: datetime
    evento_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class SalidaBodegaItemCrear(BaseModel):
    salida_id: int
    item_id: int


class SalidaBodegaItemRespuesta(SalidaBodegaItemCrear):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =====================================================
# ------------------ DEVOLUCIONES ---------------------
# =====================================================

class DevolucionItemCrear(BaseModel):
    item_id: int
    notas: str | None = None


class DevolucionItemRespuesta(BaseModel):
    id: int
    item_id: int
    fecha_devolucion: datetime
    notas: str | None = None

    model_config = ConfigDict(from_attributes=True)