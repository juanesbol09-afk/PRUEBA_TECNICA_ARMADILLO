# Sistema de Control de Recursos – FastAPI + PostgreSQL

Este proyecto implementa un sistema completo para gestionar el ciclo de vida de recursos físicos
que se asignan, utilizan, liberan y devuelven a bodega. Está desarrollado con FastAPI y PostgreSQL,
siguiendo buenas prácticas de arquitectura, documentación y diseño de API.

---

## Características principales

- Gestión de recursos y unidades físicas por serial.
- Control de salidas desde bodega.
- Asignación de unidades a personas dentro de eventos.
- Liberación de unidades.
- Registro de devoluciones.
- Trazabilidad completa cronológica por cada unidad.

---

## Arquitectura del proyecto
PRUEBA_TECNICA_ARMADILLO/
 ├─ app/
 │   ├─ main.py
 │   ├─ database.py
 │   ├─ models.py
 │   ├─ schemas.py
 │   ├─ routers/
 │   │    ├─ resources.py
 │   │    ├─ events.py
 │   │    ├─ outputs.py
 │   │
 ├─ dashboard.py
 ├─ README.md
 └─ script.sql

---

## Modelo de datos (descripción)

### Recursos → Items → Salidas → Asignaciones → Devoluciones

Cada unidad puede tener múltiples ciclos de:
1. Salida desde bodega
2. Asignaciones dentro de eventos
3. Liberaciones
4. Devoluciones finales

Esto permite tener trazabilidad total.

---

## Endpoints principales

### Recursos
- `GET /recursos/`  
- `POST /recursos/`
- `GET /recursos/items`
- `POST /recursos/items`
- `GET /recursos/items/{id}/historial`
- `GET /recursos/items/{id}/trazabilidad`

### Eventos
- `GET /eventos/`
- `POST /eventos/`
- `POST /eventos/asignar-item`
- `POST /eventos/liberar-item/{id}`
- `POST /eventos/devolver-item/{id}`
- `GET /eventos/{evento_id}/recursos`

### Bodega
- `GET /bodega/`
- `POST /bodega/`
- `POST /bodega/item`
- `GET /bodega/{id}/items`
- `POST /bodega/devolucion/{id}`


## Ejemplos de trazabilidad
{
  "categoria": "Cámara Sony A7",
  "serial": "ABC-445",
  "estado_actual": "Disponible en bodega",
  "ciclos": [
    {
      "salida": {
        "tipo": "salida_bodega",
        "fecha": "2025-01-01T10:00:00"
      },
      "movimientos": [
        {
          "tipo": "asignado_evento",
          "evento_nombre": "Producción Canal X",
          "fecha": "2025-01-01T12:30:00",
          "nombre_recibe": "Juan Pérez"
          "cedula_recibe": "1033111111",
          "celular_recibe": "3001234567",
          "cargo_recibe": "Productor"
        },
        {
          "tipo": "liberado_evento",
          "fecha": "2025-01-02T18:00:00"
          "nombre_recibe": "Juan Pérez"
          "cedula_recibe": "1033111111",
          "celular_recibe": "3001234567",
          "cargo_recibe": "Productor"
        },
        {
          "tipo": "devolucion_bodega",
          "fecha": "2025-01-03T08:20:00"
        }
      ]
    }
  ]
}
---

## Configuración del entorno

### 1. Crear entorno de backend
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
source venv/bin/activate.ps1


### 2. Instalar dependencias
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic   

### 3. Ejecutar servidor
uvicorn app.main:app --reload


### 3. Crear entorno Frontend
Abrir una nueva terminal
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
source venv/bin/activate.ps1

### 4. Instalar dependencias
pip install streamlit requests  

### 5. Ejecutar servidor
streamlit run dashboard.py --server.runOnSave true
---

## 🗃 Base de datos
Se proporciona de igual manera el script de SQL para la creacion de la base de datos. `script.sql`

---

Prueba técnica desarrollada por [Juan Esteban Bolivar Rodriguez].
