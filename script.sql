CREATE TABLE recursos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR NOT NULL,
    descripcion TEXT
);

CREATE TABLE items_recurso (
    id SERIAL PRIMARY KEY,
    recurso_id INT REFERENCES recursos(id),
    serial VARCHAR UNIQUE NOT NULL,
    estado VARCHAR DEFAULT 'Disponible en bodega'
);

CREATE TABLE ubicaciones (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR NOT NULL
);

CREATE TABLE eventos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR NOT NULL,
    descripcion TEXT,
    fecha DATE,
    ubicacion_id INT REFERENCES ubicaciones(id)
);

CREATE TABLE salidas_bodega (
    id SERIAL PRIMARY KEY,
    descripcion TEXT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    evento_id INT REFERENCES eventos(id)
);

CREATE TABLE salidas_bodega_items (
    id SERIAL PRIMARY KEY,
    salida_id INT REFERENCES salidas_bodega(id),
    item_id INT REFERENCES items_recurso(id),
    fecha_salida TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE uso_items_evento (
    id SERIAL PRIMARY KEY,
    item_id INT REFERENCES items_recurso(id),
    evento_id INT REFERENCES eventos(id),
    fecha_asignado TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_liberado TIMESTAMP,
    nombre_recibe VARCHAR,
    cedula_recibe VARCHAR,
    celular_recibe VARCHAR,
    cargo_recibe VARCHAR
);

CREATE TABLE devoluciones_item (
    id SERIAL PRIMARY KEY,
    item_id INT REFERENCES items_recurso(id),
    fecha_devolucion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notas TEXT
);