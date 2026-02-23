from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


# ------------------ Recursos ------------------

class Recurso(Base):
    __tablename__ = "recursos"

    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(Text)

    items = relationship("ItemRecurso", back_populates="recurso")


class ItemRecurso(Base):
    __tablename__ = "items_recurso"

    id = Column(Integer, primary_key=True)
    recurso_id = Column(Integer, ForeignKey("recursos.id"))
    serial = Column(String, unique=True, nullable=False)   # ← CAMBIADO
    estado = Column(String, default="Disponible en bodega")

    recurso = relationship("Recurso", back_populates="items")
    usos_evento = relationship("UsoItemEvento", back_populates="item")
    devoluciones = relationship("DevolucionItem", back_populates="item")


# ------------------ Ubicación ------------------

class Ubicacion(Base):
    __tablename__ = "ubicaciones"

    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)

    eventos = relationship("Evento", back_populates="ubicacion")


# ------------------ Eventos ------------------

class Evento(Base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(Text)          # ← AGREGADO PARA COINCIDIR CON SCHEMA
    fecha = Column(Date, nullable=True) # ← FLEXIBLE PARA SCHEMA
    ubicacion_id = Column(Integer, ForeignKey("ubicaciones.id"), nullable=True)

    ubicacion = relationship("Ubicacion", back_populates="eventos")
    usos = relationship("UsoItemEvento", back_populates="evento")


# ------------------ Salidas de Bodega ------------------

class SalidaBodega(Base):
    __tablename__ = "salidas_bodega"

    id = Column(Integer, primary_key=True)
    descripcion = Column(Text)   # ← AGREGADO PARA que coincida con schema
    fecha = Column(DateTime, default=datetime.utcnow)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=True)    
    items = relationship("SalidaBodegaItem", back_populates="salida")


class SalidaBodegaItem(Base):
    __tablename__ = "salidas_bodega_items"

    id = Column(Integer, primary_key=True)
    salida_id = Column(Integer, ForeignKey("salidas_bodega.id"))
    item_id = Column(Integer, ForeignKey("items_recurso.id"))
    fecha_salida = Column(DateTime, default=datetime.utcnow)   
    
    salida = relationship("SalidaBodega", back_populates="items")


# ------------------ Uso de Items en Eventos ------------------

class UsoItemEvento(Base):
    __tablename__ = "uso_items_evento"

    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("items_recurso.id"))
    evento_id = Column(Integer, ForeignKey("eventos.id"))

    fecha_asignado = Column(DateTime, default=datetime.utcnow)
    fecha_liberado = Column(DateTime, nullable=True)

    # 🔥 NUEVOS CAMPOS PERSONA
    nombre_recibe = Column(String, nullable=True)
    cedula_recibe = Column(String, nullable=True)
    celular_recibe = Column(String, nullable=True)
    cargo_recibe = Column(String, nullable=True)

    item = relationship("ItemRecurso", back_populates="usos_evento")
    evento = relationship("Evento", back_populates="usos")


# ------------------ Devoluciones ------------------

class DevolucionItem(Base):
    __tablename__ = "devoluciones_item"

    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("items_recurso.id"))
    fecha_devolucion = Column(DateTime, default=datetime.utcnow)
    notas = Column(Text)

    item = relationship("ItemRecurso", back_populates="devoluciones")
