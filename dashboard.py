import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Sistema de Control de Recursos", layout="wide")
st.title("📦 Control de recurso físico - EventLog")

menu = st.sidebar.selectbox(
    "Navegación",
    [
        "Pagina Principal",
        "Crear Recurso",
        "Crear Unidad",
        "Crear Evento",
        "Salida de Bodega",
        "Asignar unidad en evento",
        "Devolucion unidad en evento",
        "Registrar devolución a bodega",
        "Trazabilidad de la Unidad"
    ]
)

# -------------------------------------------------
# DASHBOARD PRINCIPAL
# -------------------------------------------------
if menu == "Pagina Principal":

    recursos = requests.get(f"{API_URL}/recursos/").json()
    items = requests.get(f"{API_URL}/recursos/items").json()
    eventos = requests.get(f"{API_URL}/eventos/").json()

    total_recursos = len(recursos)
    disponibles = len([i for i in items if i["estado"] == "Disponible en bodega"])
    prestados = len([i for i in items if i["estado"] == "Enviado a evento"])
    en_uso = len([i for i in items if i["estado"] == "En uso en evento"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📦 Recursos", total_recursos)
    col2.metric("🟢 Disponibles en bodega", disponibles)
    col3.metric("🟡 Enviados a eventos", prestados)
    col4.metric("🔴 En uso en eventos", en_uso)

    # ---------------- EVENTOS ----------------
    st.divider()
    st.subheader("📅 Estado del recurso fisico en los eventos")

    total_eventos = len(eventos)
    eventos_con_recursos = 0
    eventos_sin_recursos = 0

    for evento in eventos:
        usos = requests.get(f"{API_URL}/eventos/{evento['id']}/recursos").json()
        activos = [u for u in usos if u["fecha_liberado"] is None]

        if activos:
            eventos_con_recursos += 1
        else:
            eventos_sin_recursos += 1

    col1, col2, col3 = st.columns(3)
    col1.metric("📅 Total Eventos", total_eventos)
    col2.metric("🟢 Eventos con Recursos Activos", eventos_con_recursos)
    col3.metric("⚪ Eventos sin Recursos Activos", eventos_sin_recursos)

    # ---------------- DETALLE EVENTOS ----------------
    st.divider()
    st.subheader("📋 Detalle de Eventos")

    for evento in eventos:
        usos = requests.get(f"{API_URL}/eventos/{evento['id']}/recursos").json()
        activos = [u for u in usos if u["fecha_liberado"] is None]

        if activos:
            with st.expander(f"🟢 {evento['nombre']} (Recursos activos: {len(activos)})"):
                for uso in activos:
                    item_info = next((i for i in items if i["id"] == uso["item_id"]), None)
                    if item_info:
                        fecha_limpia = uso["fecha_asignado"].replace("T", " ").split(".")[0]

                        st.write(
                            f"• **{item_info['serial']}** "
                            f"({item_info['estado']}) — Desde: {fecha_limpia}"
                        )
        else:
            st.expander(f"⚪ {evento['nombre']} (Sin recursos activos)")

    # ---------------- RECURSOS Y UNIDADES ----------------
    st.divider()
    st.subheader("📦 Recursos y unidades")

    for recurso in recursos:
        items_recurso = [i for i in items if i["recurso_id"] == recurso["id"]]

        with st.expander(f"{recurso['nombre']} ({len(items_recurso)} items)"):

            for item in items_recurso:

                estado_icono = ""
                evento_actual = None  

                if item["estado"] == "Disponible en bodega":
                    estado_icono = "🟢 Disponible en bodega"

                elif item["estado"] == "Enviado a evento":
                    estado_icono = "🟡 Enviado a evento"

                    # Buscar evento actual también para Enviado a evento
                    for evento in eventos:
                        usos = requests.get(f"{API_URL}/eventos/{evento['id']}/recursos").json()
                        for uso in usos:
                            if uso["item_id"] == item["id"] and uso["fecha_liberado"] is None:
                                evento_actual = evento["nombre"]

                elif item["estado"] == "En uso en evento":
                    estado_icono = "🔴 En uso en evento"

                    # Ya tenías esto pero solo para "En uso"
                    for evento in eventos:
                        usos = requests.get(f"{API_URL}/eventos/{evento['id']}/recursos").json()
                        for uso in usos:
                            if uso["item_id"] == item["id"] and uso["fecha_liberado"] is None:
                                evento_actual = evento["nombre"]

                st.write(f"• **{item['serial']}** — {estado_icono}")

                if evento_actual:
                    st.caption(f"   → 🎯 Evento: {evento_actual}")
                    

    # ---------------- QUIÉN TIENE QUÉ ----------------
    st.divider()
    st.subheader("👤 Recursos asignados actualmente")
   
    tabla_asignados = []

    for evento in eventos:
        usos = requests.get(f"{API_URL}/eventos/{evento['id']}/recursos").json()

        for uso in usos:
            if uso["fecha_liberado"] is None:
                item_info = next((i for i in items if i["id"] == uso["item_id"]), None)

                if item_info:
                    fecha_limpia = uso["fecha_asignado"].replace("T", " ").split(".")[0]

                    tabla_asignados.append({
                        "Evento": evento["nombre"],
                        "Item": item_info["serial"],
                        "Nombre": uso["nombre_recibe"],
                        "Cédula": uso["cedula_recibe"],
                        "Celular": uso["celular_recibe"],
                        "Cargo": uso["cargo_recibe"],
                        "Desde": fecha_limpia
                    })

    if tabla_asignados:
        st.dataframe(tabla_asignados, use_container_width=True)
    else:
        st.info("No hay recursos actualmente asignados")

# -------------------------------------------------
# CREAR RECURSO
# -------------------------------------------------
elif menu == "Crear Recurso":

    nombre = st.text_input("Nombre")
    descripcion = st.text_area("Descripción")

    if st.button("Crear"):
        if not nombre.strip():
            st.error("El nombre es obligatorio")
        else:
            r = requests.post(f"{API_URL}/recursos/", json={
            "nombre": nombre,
            "descripcion": descripcion
        })

        if r.status_code == 200:
            st.success("Recurso creado correctamente")
        else:
            st.error(r.text)

# -------------------------------------------------
# CREAR UNIDAD DEL RECURSO FISICO
# -------------------------------------------------
elif menu == "Crear Unidad":

    recursos = requests.get(f"{API_URL}/recursos/").json()
    recurso_map = {r["nombre"]: r["id"] for r in recursos}

    recurso_sel = st.selectbox("Recurso", list(recurso_map.keys()))
    serial = st.text_input("Serial")

    if st.button("Crear Unidad"):
        if not serial.strip():
            st.error("El serial es obligatorio")
        else:
            r = requests.post(f"{API_URL}/recursos/items", json={
            "recurso_id": recurso_map[recurso_sel],
            "serial": serial
        })

        if r.status_code == 200:
            st.success("Unidad creada correctamente")
        else:
            st.error(r.text)

# -------------------------------------------------
# CREAR EVENTO (SALIDA AUTOMÁTICA)
# -------------------------------------------------
elif menu == "Crear Evento":

    nombre = st.text_input("Nombre del evento")
    descripcion = st.text_area("Descripción")

    if st.button("Crear Evento"):
        if not nombre.strip():
            st.error("El nombre del evento es obligatorio")
        else:
            r = requests.post(f"{API_URL}/eventos/", json={
            "nombre": nombre,
            "descripcion": descripcion
        })

        if r.status_code == 200:
            st.success("Evento creado correctamente")
        else:
            st.error(r.text)

# -------------------------------------------------
# SALIDA DE BODEGA (AGREGAR ITEM A SALIDA)
# -------------------------------------------------
elif menu == "Salida de Bodega":

    salidas = requests.get(f"{API_URL}/bodega/").json()
    recursos = requests.get(f"{API_URL}/recursos/").json()
    items = requests.get(f"{API_URL}/recursos/items").json()

    salida_map = {s["descripcion"]: s["id"] for s in salidas}
    recurso_map = {r["nombre"]: r["id"] for r in recursos}

    salida_sel = st.selectbox("Salida de bodega", list(salida_map.keys()))
    recurso_sel = st.selectbox("Filtrar por recurso", list(recurso_map.keys()))

    items_filtrados = [
        i for i in items
        if i["estado"] == "Disponible en bodega"
        and i["recurso_id"] == recurso_map[recurso_sel]
    ]

    if not items_filtrados:
        st.warning("No hay unidades disponibles para este recurso")
    else:
        item_map = {i["serial"]: i["id"] for i in items_filtrados}
        item_sel = st.selectbox("Unidad Disponible", list(item_map.keys()))

        if st.button("Agregar"):
            r = requests.post(f"{API_URL}/bodega/item", json={
                "salida_id": salida_map[salida_sel],
                "item_id": item_map[item_sel]
            })

            if r.status_code == 200:
                st.success("Unidad agregado correctamente")
            else:
                st.error(r.text)

# -------------------------------------------------
# ASIGNAR UNIDAD A EVENTO
# -------------------------------------------------
elif menu == "Asignar unidad en evento":

    eventos = requests.get(f"{API_URL}/eventos/").json()
    recursos = requests.get(f"{API_URL}/recursos/").json()
    items = requests.get(f"{API_URL}/recursos/items").json()
    salidas = requests.get(f"{API_URL}/bodega/").json()

    evento_map = {e["nombre"]: e["id"] for e in eventos}
    evento_sel = st.selectbox("Evento", list(evento_map.keys()))
    evento_id = evento_map[evento_sel]

    salida_evento = next(
        (s for s in salidas if s.get("evento_id") == evento_id),
        None
    )

    if not salida_evento:
        st.warning("Este evento no tiene recurso fisico asociado")
    else:
        response_items = requests.get(
            f"{API_URL}/bodega/{salida_evento['id']}/items"
        )

        items_salida = response_items.json()
        ids_items_salida = [i["item_id"] for i in items_salida]

        recurso_map = {r["nombre"]: r["id"] for r in recursos}
        recurso_sel = st.selectbox("Categoría", list(recurso_map.keys()))
        recurso_id = recurso_map[recurso_sel]

        items_filtrados = [
            i for i in items
            if i["id"] in ids_items_salida
            and i["recurso_id"] == recurso_id
            and i["estado"] == "Enviado a evento"
        ]

        if not items_filtrados:
            st.warning("No hay Unidades disponibles para este evento")
        else:
            item_map = {i["serial"]: i["id"] for i in items_filtrados}
            item_sel = st.selectbox("Unidad", list(item_map.keys()))

            st.subheader("Datos de quien recibe")
            nombre = st.text_input("Nombre")
            cedula = st.text_input("Cédula")
            celular = st.text_input("Celular")
            cargo = st.selectbox(
                "Cargo",
                ["Productor", "Director", "Coordinador", "Auxiliar logístico"]
            )

            if st.button("Asignar"):

                if not nombre.strip() or not cedula.strip() or not celular.strip():
                    st.error("Nombre, cédula y celular son obligatorios")
                else:
                    r = requests.post(
                        f"{API_URL}/eventos/asignar-item",
                        json={
                            "evento_id": evento_id,
                            "item_id": item_map[item_sel],
                            "nombre_recibe": nombre,
                            "cedula_recibe": cedula,
                            "celular_recibe": celular,
                            "cargo_recibe": cargo
                    }
                )

                if r.status_code == 200:
                    st.success("Asignado correctamente")
                else:
                    st.error(r.text)

# -------------------------------------------------
# DEVOLUCION A BIENESTAR
# -------------------------------------------------
elif menu == "Devolucion unidad en evento":

    eventos = requests.get(f"{API_URL}/eventos/").json()
    recursos = requests.get(f"{API_URL}/recursos/").json()
    items = requests.get(f"{API_URL}/recursos/items").json()

    evento_map = {e["nombre"]: e["id"] for e in eventos}
    evento_sel = st.selectbox("Evento", list(evento_map.keys()))
    evento_id = evento_map[evento_sel]

    recurso_map = {r["nombre"]: r["id"] for r in recursos}
    recurso_sel = st.selectbox("Categoría", list(recurso_map.keys()))
    recurso_id = recurso_map[recurso_sel]

    usos = requests.get(
        f"{API_URL}/eventos/{evento_id}/recursos"
    ).json()

    items_en_uso_evento = []

    for uso in usos:
        if uso["fecha_liberado"] is None:
            item_info = next(
                (i for i in items if i["id"] == uso["item_id"]
                 and i["recurso_id"] == recurso_id
                 and i["estado"] == "En uso en evento"),
                None
            )
            if item_info:
                items_en_uso_evento.append(item_info)

    if not items_en_uso_evento:
        st.warning("No hay unidades en uso para esta categoría en este evento")
    else:
        item_map = {i["serial"]: i["id"] for i in items_en_uso_evento}
        item_sel = st.selectbox("Unidad en uso", list(item_map.keys()))

        if st.button("Liberar"):
            r = requests.post(
                f"{API_URL}/eventos/liberar-item/{item_map[item_sel]}"
            )

            if r.status_code == 200:
                st.success("Unidad devuelta correctamente")
            else:
                st.error(r.text)
# -------------------------------------------------
# REGISTRAR DEVOLUCIÓN
# -------------------------------------------------
elif menu == "Registrar devolución a bodega":

    eventos = requests.get(f"{API_URL}/eventos/").json()
    recursos = requests.get(f"{API_URL}/recursos/").json()
    items = requests.get(f"{API_URL}/recursos/items").json()

    evento_map = {e["nombre"]: e["id"] for e in eventos}
    evento_sel = st.selectbox("Evento", list(evento_map.keys()))
    evento_id = evento_map[evento_sel]

    recurso_map = {r["nombre"]: r["id"] for r in recursos}
    recurso_sel = st.selectbox("Categoría", list(recurso_map.keys()))
    recurso_id = recurso_map[recurso_sel]

    salidas = requests.get(f"{API_URL}/bodega/").json()
    salida_evento = next(
        (s for s in salidas if s.get("evento_id") == evento_id),
        None
    )

    if not salida_evento:
        st.warning("Este evento no tiene salida asociada")
    else:
        response_items = requests.get(
            f"{API_URL}/bodega/{salida_evento['id']}/items"
        )

        items_salida = response_items.json()
        ids_items_salida = [i["item_id"] for i in items_salida]

        items_prestados = [
            i for i in items
            if i["id"] in ids_items_salida
            and i["recurso_id"] == recurso_id
            and i["estado"] == "Enviado a evento"
        ]

        if not items_prestados:
            st.warning("No hay unidades pendientes de devolución")
        else:
            item_map = {i["serial"]: i["id"] for i in items_prestados}
            item_sel = st.selectbox("Item", list(item_map.keys()))

            if st.button("Devolución a bodega"):
                r = requests.post(
                    f"{API_URL}/bodega/devolucion/{item_map[item_sel]}"
                )

                if r.status_code == 200:
                    st.success("Unidad devuelto correctamente")
                else:
                    st.error(r.text)
# -------------------------------------------------
# TRAZABILIDAD
# -------------------------------------------------

elif menu == "Trazabilidad de la Unidad":

    st.subheader("📍 Historial Completo de la Unidad")

    items = requests.get(f"{API_URL}/recursos/items").json()
    recursos = requests.get(f"{API_URL}/recursos/").json()

    recurso_map = {r["nombre"]: r["id"] for r in recursos}
    recurso_sel = st.selectbox("Categoría", list(recurso_map.keys()))
    recurso_id = recurso_map[recurso_sel]

    items_filtrados = [
        i for i in items if i["recurso_id"] == recurso_id
    ]

    if not items_filtrados:
        st.warning("No hay unidades para esta categoría")
    else:
        item_map = {i["serial"]: i["id"] for i in items_filtrados}
        item_sel = st.selectbox("Unidad", list(item_map.keys()))

        if st.button("Consultar"):

            r = requests.get(
                f"{API_URL}/recursos/items/{item_map[item_sel]}/trazabilidad"
            )

            if r.status_code != 200:
                st.error("Error consultando trazabilidad")
            else:
                data = r.json()

                # ---------------- INFORMACIÓN GENERAL ----------------
                st.markdown("## 📦 Información General")
                st.markdown(f"**Categoría:** {data.get('categoria')}")
                st.markdown(f"**Serial:** {data.get('serial')}")
                st.markdown(f"**Estado actual:** {data.get('estado_actual')}")
                st.divider()

                # ---------------- HISTORIAL ----------------
                st.markdown("## 🕓 Historial de uso")

                ciclos = data.get("ciclos", [])

                if not ciclos:
                    st.info("No hay historial para esta unidad")
                else:
                    for idx, ciclo in enumerate(ciclos, start=1):

                        st.markdown("---")
                        st.markdown(f"### 🔄 Uso {idx}")

                        # 🟢 SALIDA
                        salida = ciclo.get("salida")
                        if salida and salida.get("fecha"):
                            fecha = salida["fecha"].replace("T", " ").split(".")[0]
                            st.markdown(f"🟢 **Salida de bodega** — {fecha}")

                        # 🟡🟠🔵 MOVIMIENTOS
                        for movimiento in ciclo.get("movimientos", []):

                            tipo = movimiento.get("tipo")
                            fecha_raw = movimiento.get("fecha")

                            if not fecha_raw:
                                continue

                            fecha = fecha_raw.replace("T", " ").split(".")[0]

                            if tipo == "asignado_evento":
                                st.markdown(
                                    f"🟡 **Asignación en evento** "
                                    f"({movimiento.get('evento_nombre')}) — {fecha}"
                                )
                                st.caption(
                                    f"👤 Entregado a: "
                                    f"{movimiento.get('nombre_recibe')} | "
                                    f"{movimiento.get('cargo_recibe')} | "
                                    f"CC: {movimiento.get('cedula_recibe')} |"
                                    f"CEL: {movimiento.get('celular_recibe')}"
                                )

                            elif tipo == "liberado_evento":
                                st.markdown(
                                    f"🟠 **Liberación** "
                                    f"({movimiento.get('evento_nombre')}) — {fecha}"
                                )
                                st.caption(
                                    f"👤 Devuelto por: "
                                    f"{movimiento.get('nombre_recibe')} | "
                                    f"{movimiento.get('cargo_recibe')} | "
                                    f"CC: {movimiento.get('cedula_recibe')} |"
                                    f"CEL: {movimiento.get('celular_recibe')}"
                                )

                            elif tipo == "devolucion_bodega":
                                st.markdown(f"🔵 **Devolución a bodega** — {fecha}")
                