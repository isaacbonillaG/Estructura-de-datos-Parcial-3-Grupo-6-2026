# ============================================================
#  PROGRAMA ESTADÍSTICO DE OPTIMIZACIÓN ENERGÉTICA (PEO-E)
#  Ministerio de Minas y Energía - Colombia
#  Estructura de Datos - Parcial 3
#  Universidad Popular del Cesar
#
#  Ejecutar: python3 Parcial_3.py
# ============================================================

import csv
import json
import heapq
import os
from enum import IntEnum
from dataclasses import dataclass, field
from typing import Optional
import matplotlib
matplotlib.use('TkAgg')  # cambiar a 'Agg' si no hay entorno gráfico
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import numpy as np

# ============================================================
#  ENUMERACIONES
# ============================================================

class TipoNodo(IntEnum):
    HIDROELECTRICA = 0
    TERMOELECTRICA = 1
    SOLAR          = 2
    EOLICA         = 3
    CIUDAD         = 4

class EstadoNodo(IntEnum):
    ACTIVO   = 0
    INACTIVO = 1

TIPO_NOMBRE = {
    TipoNodo.HIDROELECTRICA: "Hidroeléctrica",
    TipoNodo.TERMOELECTRICA: "Termoeléctrica",
    TipoNodo.SOLAR:          "Solar",
    TipoNodo.EOLICA:         "Eólica",
    TipoNodo.CIUDAD:         "Ciudad",
}

TIPO_COLOR = {
    TipoNodo.HIDROELECTRICA: "#2196F3",
    TipoNodo.TERMOELECTRICA: "#FF5722",
    TipoNodo.SOLAR:          "#FFC107",
    TipoNodo.EOLICA:         "#4CAF50",
    TipoNodo.CIUDAD:         "#9C27B0",
}

# ============================================================
#  ESTRUCTURAS DE DATOS
# ============================================================

@dataclass
class Transaccion:
    id: int
    anio: int
    mes: int
    energia_kwh: float
    costo_total: float
    descripcion: str = ""

@dataclass
class Nodo:
    id: int
    nombre: str
    tipo: TipoNodo
    estado: EstadoNodo = EstadoNodo.ACTIVO
    region: str = ""
    departamento: str = ""
    capacidad_mw: float = 0.0
    generacion_mw: float = 0.0
    consumo_kwh: float = 0.0
    costo_operacion: float = 0.0
    anio_creacion: int = 2024
    transacciones: list = field(default_factory=list)

@dataclass
class Arista:
    id_origen: int
    id_destino: int
    costo_transmision: float = 0.0
    capacidad_max_mw: float = 0.0
    perdida_porc: float = 0.0
    tipo_linea: str = ""
    estado: EstadoNodo = EstadoNodo.ACTIVO
    anio_instalacion: int = 2024
    transacciones: list = field(default_factory=list)

# ============================================================
#  CLASE GRAFO
# ============================================================

class GrafoElectrico:

    def __init__(self):
        self.nodos: dict[int, Nodo] = {}
        self.aristas: dict[tuple, Arista] = {}
        self._contador_nodos = 0
        self._contador_tx = 0

    # ---------- helpers ----------

    def _nuevo_id_nodo(self):
        self._contador_nodos += 1
        return self._contador_nodos

    def _nuevo_id_tx(self):
        self._contador_tx += 1
        return self._contador_tx

    def _input_float(self, msg, default=0.0):
        try:
            return float(input(msg) or default)
        except ValueError:
            return default

    def _input_int(self, msg, default=0):
        try:
            return int(input(msg) or default)
        except ValueError:
            return default

    # ============================================================
    #  CRUD NODOS
    # ============================================================

    def crear_nodo(self):
        print("\n-- Crear Nodo --")
        nombre = input("Nombre: ").strip()
        print("Tipo: 0=Hidroeléctrica  1=Termoeléctrica  2=Solar  3=Eólica  4=Ciudad")
        tipo = TipoNodo(self._input_int("Tipo: ", 4))
        region = input("Región: ").strip()
        depto  = input("Departamento: ").strip()
        cap    = self._input_float("Capacidad instalada (MW): ")
        if tipo != TipoNodo.CIUDAD:
            gen  = self._input_float("Generación actual (MW): ")
            cop  = self._input_float("Costo operación ($/MWh): ")
            cons = 0.0
        else:
            gen  = 0.0
            cop  = 0.0
            cons = self._input_float("Consumo actual (KWh): ")
        anio = self._input_int("Año creación: ", 2024)

        nid = self._nuevo_id_nodo()
        self.nodos[nid] = Nodo(
            id=nid, nombre=nombre, tipo=tipo,
            region=region, departamento=depto,
            capacidad_mw=cap, generacion_mw=gen,
            consumo_kwh=cons, costo_operacion=cop,
            anio_creacion=anio
        )
        print(f"Nodo creado con ID: {nid}")
        return nid

    def modificar_nodo(self, nid):
        n = self.nodos.get(nid)
        if not n:
            print("Nodo no encontrado.")
            return
        print(f"\n-- Modificar Nodo [{n.nombre}] --")
        print(f"1. Nombre          [{n.nombre}]")
        print(f"2. Región          [{n.region}]")
        print(f"3. Departamento    [{n.departamento}]")
        print(f"4. Capacidad (MW)  [{n.capacidad_mw}]")
        print(f"5. Generación (MW) [{n.generacion_mw}]")
        print(f"6. Consumo (KWh)   [{n.consumo_kwh}]")
        print(f"7. Costo op        [{n.costo_operacion}]")
        print(f"8. Año creación    [{n.anio_creacion}]")
        op = self._input_int("Opción: ")
        if   op == 1: n.nombre         = input("Nuevo nombre: ").strip()
        elif op == 2: n.region         = input("Nueva región: ").strip()
        elif op == 3: n.departamento   = input("Nuevo depto: ").strip()
        elif op == 4: n.capacidad_mw   = self._input_float("Capacidad: ")
        elif op == 5: n.generacion_mw  = self._input_float("Generación: ")
        elif op == 6: n.consumo_kwh    = self._input_float("Consumo: ")
        elif op == 7: n.costo_operacion= self._input_float("Costo op: ")
        elif op == 8: n.anio_creacion  = self._input_int("Año: ")
        print("Nodo actualizado.")

    def eliminar_nodo(self, nid):
        if nid not in self.nodos:
            print("Nodo no encontrado.")
            return
        del self.nodos[nid]
        self.aristas = {k: v for k, v in self.aristas.items()
                        if k[0] != nid and k[1] != nid}
        print(f"Nodo {nid} eliminado.")

    def desactivar_nodo(self, nid):
        n = self.nodos.get(nid)
        if not n: print("Nodo no encontrado."); return
        n.estado = EstadoNodo.INACTIVO
        print(f"Nodo {nid} desactivado.")

    def activar_nodo(self, nid):
        n = self.nodos.get(nid)
        if not n: print("Nodo no encontrado."); return
        n.estado = EstadoNodo.ACTIVO
        print(f"Nodo {nid} activado.")

    def consultar_nodo(self, nid):
        n = self.nodos.get(nid)
        if not n: print("Nodo no encontrado."); return
        print(f"\n  ID:           {n.id}")
        print(f"  Nombre:       {n.nombre}")
        print(f"  Tipo:         {TIPO_NOMBRE[n.tipo]}")
        print(f"  Estado:       {n.estado.name}")
        print(f"  Región:       {n.region}")
        print(f"  Departamento: {n.departamento}")
        print(f"  Capacidad:    {n.capacidad_mw} MW")
        if n.tipo != TipoNodo.CIUDAD:
            print(f"  Generación:   {n.generacion_mw} MW")
            print(f"  Costo op:     ${n.costo_operacion}/MWh")
        else:
            print(f"  Consumo:      {n.consumo_kwh} KWh")
        print(f"  Año creación: {n.anio_creacion}")
        print(f"  Transacciones:{len(n.transacciones)}")

    def listar_nodos(self, solo_activos=False):
        print(f"\n  {'ID':>4}  {'Nombre':<25} {'Tipo':<16} {'Estado':<10} {'Cap(MW)':>8}  Región")
        print("  " + "-"*75)
        for n in self.nodos.values():
            if solo_activos and n.estado == EstadoNodo.INACTIVO:
                continue
            print(f"  {n.id:>4}  {n.nombre:<25} {TIPO_NOMBRE[n.tipo]:<16} "
                  f"{n.estado.name:<10} {n.capacidad_mw:>8.1f}  {n.region}")
        print(f"  Total: {len(self.nodos)} nodos")

    # ============================================================
    #  CRUD ARISTAS
    # ============================================================

    def crear_arista(self):
        print("\n-- Crear Línea de Transmisión --")
        orig = self._input_int("ID Nodo origen:  ")
        dest = self._input_int("ID Nodo destino: ")
        if orig not in self.nodos or dest not in self.nodos:
            print("Nodo(s) no encontrado(s).")
            return False
        costo  = self._input_float("Costo transmisión ($/KWh): ")
        cap    = self._input_float("Capacidad máxima (MW): ")
        perd   = self._input_float("% Pérdida: ")
        tipo   = input("Tipo de línea: ").strip()
        anio   = self._input_int("Año instalación: ", 2024)
        self.aristas[(orig, dest)] = Arista(
            id_origen=orig, id_destino=dest,
            costo_transmision=costo, capacidad_max_mw=cap,
            perdida_porc=perd, tipo_linea=tipo,
            anio_instalacion=anio
        )
        print(f"Línea {orig} → {dest} creada.")
        return True

    def modificar_arista(self, orig, dest):
        a = self.aristas.get((orig, dest))
        if not a: print("Línea no encontrada."); return
        print(f"\n-- Modificar Línea {orig} → {dest} --")
        print(f"1. Costo transmisión [{a.costo_transmision}]")
        print(f"2. Capacidad máx.   [{a.capacidad_max_mw}]")
        print(f"3. % Pérdida        [{a.perdida_porc}]")
        print(f"4. Tipo de línea    [{a.tipo_linea}]")
        print(f"5. Año instalación  [{a.anio_instalacion}]")
        op = self._input_int("Opción: ")
        if   op == 1: a.costo_transmision = self._input_float("Nuevo costo: ")
        elif op == 2: a.capacidad_max_mw  = self._input_float("Nueva capacidad: ")
        elif op == 3: a.perdida_porc      = self._input_float("Nuevo % pérdida: ")
        elif op == 4: a.tipo_linea        = input("Nuevo tipo: ").strip()
        elif op == 5: a.anio_instalacion  = self._input_int("Nuevo año: ")
        print("Línea actualizada.")

    def eliminar_arista(self, orig, dest):
        if (orig, dest) in self.aristas:
            del self.aristas[(orig, dest)]
            print("Línea eliminada.")
        else:
            print("Línea no encontrada.")

    def desactivar_arista(self, orig, dest):
        a = self.aristas.get((orig, dest))
        if not a: print("Línea no encontrada."); return
        a.estado = EstadoNodo.INACTIVO
        print("Línea desactivada.")

    def consultar_arista(self, orig, dest):
        a = self.aristas.get((orig, dest))
        if not a: print("Línea no encontrada."); return
        print(f"\n  Línea:     {a.id_origen} → {a.id_destino}")
        print(f"  Costo:     ${a.costo_transmision:.4f}/KWh")
        print(f"  Capacidad: {a.capacidad_max_mw} MW")
        print(f"  Pérdida:   {a.perdida_porc} %")
        print(f"  Tipo:      {a.tipo_linea}")
        print(f"  Estado:    {a.estado.name}")
        print(f"  Año inst.: {a.anio_instalacion}")

    def listar_aristas(self):
        print(f"\n  {'Orig':>5} {'Dest':>5} {'Costo($/KWh)':>13} {'Cap(MW)':>9} {'Pérd%':>6}  Tipo")
        print("  " + "-"*65)
        for a in self.aristas.values():
            print(f"  {a.id_origen:>5} {a.id_destino:>5} {a.costo_transmision:>13.4f} "
                  f"{a.capacidad_max_mw:>9.1f} {a.perdida_porc:>6.1f}  {a.tipo_linea}")
        print(f"  Total: {len(self.aristas)} líneas")

    # ============================================================
    #  TRANSACCIONES
    # ============================================================

    def agregar_transaccion_nodo(self, nid):
        n = self.nodos.get(nid)
        if not n: print("Nodo no encontrado."); return
        t = Transaccion(
            id=self._nuevo_id_tx(),
            anio=self._input_int("Año: "),
            mes=self._input_int("Mes (1-12): "),
            energia_kwh=self._input_float("Energía (KWh): "),
            costo_total=self._input_float("Costo total ($): "),
            descripcion=input("Descripción: ").strip()
        )
        n.transacciones.append(t)
        print(f"Transacción registrada (ID={t.id}).")

    def agregar_transaccion_arista(self, orig, dest):
        a = self.aristas.get((orig, dest))
        if not a: print("Línea no encontrada."); return
        t = Transaccion(
            id=self._nuevo_id_tx(),
            anio=self._input_int("Año: "),
            mes=self._input_int("Mes (1-12): "),
            energia_kwh=self._input_float("Energía (KWh): "),
            costo_total=self._input_float("Costo total ($): "),
            descripcion=input("Descripción: ").strip()
        )
        a.transacciones.append(t)
        print(f"Transacción registrada (ID={t.id}).")

    # ============================================================
    #  FILTROS POR AÑO
    # ============================================================

    def filtrar_nodos_por_anio(self, desde, hasta):
        print(f"\n  Nodos creados entre {desde} y {hasta}:")
        count = 0
        for n in self.nodos.values():
            if desde <= n.anio_creacion <= hasta:
                print(f"  [{n.id:>3}] {n.nombre:<25} {TIPO_NOMBRE[n.tipo]:<16} {n.estado.name}  {n.anio_creacion}")
                count += 1
        print(f"  Total: {count}")

    def filtrar_transacciones_por_anio(self, desde, hasta):
        print(f"\n  Transacciones entre {desde} y {hasta}:")
        total_e = total_c = 0
        for n in self.nodos.values():
            for t in n.transacciones:
                if desde <= t.anio <= hasta:
                    print(f"  Nodo [{n.nombre}] {t.anio}/{t.mes:02d}  {t.energia_kwh:>12,.0f} KWh  ${t.costo_total:>16,.2f}")
                    total_e += t.energia_kwh
                    total_c += t.costo_total
        for a in self.aristas.values():
            for t in a.transacciones:
                if desde <= t.anio <= hasta:
                    print(f"  Línea [{a.id_origen}→{a.id_destino}] {t.anio}/{t.mes:02d}  {t.energia_kwh:>12,.0f} KWh  ${t.costo_total:>16,.2f}")
                    total_e += t.energia_kwh
                    total_c += t.costo_total
        print(f"\n  TOTAL Energía: {total_e:,.0f} KWh")
        print(f"  TOTAL Costo:   ${total_c:,.2f}")

    # ============================================================
    #  ESTADÍSTICAS CONSOLA
    # ============================================================

    def estadisticas_resumen(self):
        from collections import Counter
        conteo = Counter(n.tipo for n in self.nodos.values())
        activos   = sum(1 for n in self.nodos.values() if n.estado == EstadoNodo.ACTIVO)
        cap_total = sum(n.capacidad_mw for n in self.nodos.values())
        gen_total = sum(n.generacion_mw for n in self.nodos.values())
        con_total = sum(n.consumo_kwh for n in self.nodos.values())

        print("\n  [ NODOS ]")
        print(f"  Total:             {len(self.nodos)}")
        print(f"  Activos:           {activos}")
        print(f"  Inactivos:         {len(self.nodos) - activos}")
        for tipo in TipoNodo:
            print(f"  {TIPO_NOMBRE[tipo]:<18}: {conteo[tipo]}")

        print("\n  [ CAPACIDAD Y GENERACIÓN ]")
        print(f"  Cap. total:        {cap_total:,.1f} MW")
        print(f"  Generación actual: {gen_total:,.1f} MW")
        print(f"  Consumo total:     {con_total:,.0f} KWh")

        costos = [a.costo_transmision for a in self.aristas.values()]
        print("\n  [ LÍNEAS DE TRANSMISIÓN ]")
        print(f"  Total:             {len(self.aristas)}")
        if costos:
            print(f"  Costo mín:         ${min(costos):.4f}/KWh")
            print(f"  Costo máx:         ${max(costos):.4f}/KWh")
            print(f"  Costo prom:        ${sum(costos)/len(costos):.4f}/KWh")

    # ============================================================
    #  ALGORITMOS DE GRAFOS
    # ============================================================

    # --- Union-Find para Kruskal ---
    def _uf_find(self, padre, x):
        if padre[x] != x:
            padre[x] = self._uf_find(padre, padre[x])
        return padre[x]

    def _uf_union(self, padre, rango, x, y):
        px, py = self._uf_find(padre, x), self._uf_find(padre, y)
        if px == py: return False
        if rango[px] < rango[py]: px, py = py, px
        padre[py] = px
        if rango[px] == rango[py]: rango[px] += 1
        return True

    def costo_optimo_kruskal(self):
        print("\n-- Costo Óptimo de Distribución (Kruskal MST) --")
        activas = [(a.costo_transmision, a.id_origen, a.id_destino)
                   for a in self.aristas.values() if a.estado == EstadoNodo.ACTIVO]
        activas.sort()

        ids = [n.id for n in self.nodos.values() if n.estado == EstadoNodo.ACTIVO]
        padre = {i: i for i in ids}
        rango  = {i: 0 for i in ids}

        costo_total = 0
        mst = []
        for costo, o, d in activas:
            if self._uf_union(padre, rango, o, d):
                costo_total += costo
                mst.append((o, d, costo))
                no = self.nodos.get(o, Nodo(o,"?",TipoNodo.CIUDAD)).nombre
                nd = self.nodos.get(d, Nodo(d,"?",TipoNodo.CIUDAD)).nombre
                print(f"  {no:<25} → {nd:<25}  ${costo:.4f}/KWh")

        componentes = len(set(self._uf_find(padre, i) for i in ids))
        print(f"\n  Líneas en MST:         {len(mst)}")
        print(f"  Costo total acumulado: ${costo_total:.4f}/KWh")
        print(f"  Nodos cubiertos:       {len(ids)}")
        if componentes > 1:
            print(f"  ADVERTENCIA: {componentes} componentes desconectadas.")
        else:
            print("  Red completamente conectada con costo mínimo.")
        return mst, costo_total

    def ruta_mas_corta(self, origen, dest):
        print(f"\n-- Ruta de Menor Costo: {origen} → {dest} --")
        if origen not in self.nodos or dest not in self.nodos:
            print("Nodo(s) no encontrado(s)."); return

        adj = {}
        for a in self.aristas.values():
            if a.estado == EstadoNodo.ACTIVO:
                adj.setdefault(a.id_origen, []).append((a.id_destino, a.costo_transmision))
                adj.setdefault(a.id_destino, []).append((a.id_origen, a.costo_transmision))

        dist = {i: float('inf') for i in self.nodos}
        prev = {i: -1 for i in self.nodos}
        dist[origen] = 0
        pq = [(0, origen)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]: continue
            for v, w in adj.get(u, []):
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    prev[v] = u
                    heapq.heappush(pq, (dist[v], v))

        if dist[dest] == float('inf'):
            print("  No existe ruta entre los nodos."); return

        ruta = []
        cur = dest
        while cur != -1:
            ruta.append(cur)
            cur = prev[cur]
        ruta.reverse()

        nombres = [self.nodos[i].nombre if i in self.nodos else str(i) for i in ruta]
        print("  Ruta: " + " → ".join(nombres))
        print(f"  Costo total: ${dist[dest]:.4f}/KWh")

    # ============================================================
    #  PERSISTENCIA CSV
    # ============================================================

    def guardar_datos(self, archivo):
        with open(archivo, 'w', newline='', encoding='utf-8') as f:
            f.write("[NODOS]\n")
            f.write("id,nombre,tipo,estado,region,departamento,capacidadMW,generacionMW,consumoKWh,costoOp,anio\n")
            for n in self.nodos.values():
                f.write(f"{n.id},{n.nombre},{int(n.tipo)},{int(n.estado)},"
                        f"{n.region},{n.departamento},{n.capacidad_mw},"
                        f"{n.generacion_mw},{n.consumo_kwh},{n.costo_operacion},{n.anio_creacion}\n")

            f.write("[ARISTAS]\n")
            f.write("origen,destino,costo,capacidad,perdida,tipo,estado,anio\n")
            for a in self.aristas.values():
                f.write(f"{a.id_origen},{a.id_destino},{a.costo_transmision},"
                        f"{a.capacidad_max_mw},{a.perdida_porc},{a.tipo_linea},"
                        f"{int(a.estado)},{a.anio_instalacion}\n")

            f.write("[TRANSACCIONES_NODOS]\n")
            f.write("idNodo,idTx,anio,mes,energiaKWh,costo,descripcion\n")
            for n in self.nodos.values():
                for t in n.transacciones:
                    f.write(f"{n.id},{t.id},{t.anio},{t.mes},"
                            f"{t.energia_kwh},{t.costo_total},{t.descripcion}\n")

            f.write("[TRANSACCIONES_ARISTAS]\n")
            f.write("orig,dest,idTx,anio,mes,energiaKWh,costo,descripcion\n")
            for a in self.aristas.values():
                for t in a.transacciones:
                    f.write(f"{a.id_origen},{a.id_destino},{t.id},{t.anio},{t.mes},"
                            f"{t.energia_kwh},{t.costo_total},{t.descripcion}\n")

            f.write("[FIN]\n")
        print(f"Datos guardados en: {archivo}")

    def cargar_datos(self, archivo):
        if not os.path.exists(archivo):
            print(f"Archivo no encontrado: {archivo}"); return False

        self.nodos.clear()
        self.aristas.clear()
        self._contador_nodos = 0
        self._contador_tx = 0

        seccion = ""
        primera = True
        with open(archivo, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                if not linea: continue
                if linea.startswith('['):
                    seccion = linea; primera = True; continue
                if primera: primera = False; continue
                if linea == '[FIN]': break

                c = linea.split(',')

                if seccion == "[NODOS]" and len(c) >= 11:
                    n = Nodo(
                        id=int(c[0]), nombre=c[1], tipo=TipoNodo(int(c[2])),
                        estado=EstadoNodo(int(c[3])), region=c[4],
                        departamento=c[5], capacidad_mw=float(c[6]),
                        generacion_mw=float(c[7]), consumo_kwh=float(c[8]),
                        costo_operacion=float(c[9]), anio_creacion=int(c[10])
                    )
                    self.nodos[n.id] = n
                    if n.id > self._contador_nodos: self._contador_nodos = n.id

                elif seccion == "[ARISTAS]" and len(c) >= 8:
                    a = Arista(
                        id_origen=int(c[0]), id_destino=int(c[1]),
                        costo_transmision=float(c[2]), capacidad_max_mw=float(c[3]),
                        perdida_porc=float(c[4]), tipo_linea=c[5],
                        estado=EstadoNodo(int(c[6])), anio_instalacion=int(c[7])
                    )
                    self.aristas[(a.id_origen, a.id_destino)] = a

                elif seccion == "[TRANSACCIONES_NODOS]" and len(c) >= 7:
                    nid = int(c[0])
                    if nid in self.nodos:
                        t = Transaccion(id=int(c[1]), anio=int(c[2]), mes=int(c[3]),
                                        energia_kwh=float(c[4]), costo_total=float(c[5]),
                                        descripcion=c[6])
                        self.nodos[nid].transacciones.append(t)
                        if t.id > self._contador_tx: self._contador_tx = t.id

                elif seccion == "[TRANSACCIONES_ARISTAS]" and len(c) >= 8:
                    key = (int(c[0]), int(c[1]))
                    if key in self.aristas:
                        t = Transaccion(id=int(c[2]), anio=int(c[3]), mes=int(c[4]),
                                        energia_kwh=float(c[5]), costo_total=float(c[6]),
                                        descripcion=c[7])
                        self.aristas[key].transacciones.append(t)
                        if t.id > self._contador_tx: self._contador_tx = t.id

        print(f"Datos cargados: {len(self.nodos)} nodos, {len(self.aristas)} líneas.")
        return True

    # ============================================================
    #  DATOS DE DEMOSTRACIÓN
    # ============================================================

    def cargar_datos_demo(self):
        def nodo(nombre, tipo, region, depto, cap, gen, cop, anio):
            nid = self._nuevo_id_nodo()
            self.nodos[nid] = Nodo(id=nid, nombre=nombre, tipo=tipo,
                region=region, departamento=depto, capacidad_mw=cap,
                generacion_mw=gen, costo_operacion=cop, anio_creacion=anio)
            return nid

        def ciudad(nombre, depto, cons, anio):
            nid = self._nuevo_id_nodo()
            self.nodos[nid] = Nodo(id=nid, nombre=nombre, tipo=TipoNodo.CIUDAD,
                region="Colombia", departamento=depto,
                consumo_kwh=cons, anio_creacion=anio)
            return nid

        def arista(o, d, costo, cap, perd, tipo, anio):
            self.aristas[(o,d)] = Arista(id_origen=o, id_destino=d,
                costo_transmision=costo, capacidad_max_mw=cap,
                perdida_porc=perd, tipo_linea=tipo, anio_instalacion=anio)

        def tx_nodo(nid, anio, mes, kwh, costo, desc="Generacion mensual"):
            t = Transaccion(id=self._nuevo_id_tx(), anio=anio, mes=mes,
                            energia_kwh=kwh, costo_total=costo, descripcion=desc)
            self.nodos[nid].transacciones.append(t)

        guri   = nodo("El Gurio",              TipoNodo.HIDROELECTRICA, "Andina",  "Cundinamarca", 1000, 850,  45, 1990)
        itago  = nodo("Hidroituango",           TipoNodo.HIDROELECTRICA, "Andina",  "Antioquia",    2400, 1200, 42, 2022)
        chivor = nodo("Central Chivor",         TipoNodo.HIDROELECTRICA, "Andina",  "Boyaca",        996, 800,  44, 1977)
        termo  = nodo("Termoflores",            TipoNodo.TERMOELECTRICA, "Caribe",  "Atlantico",     955, 700,  89, 2000)
        solar  = nodo("Parque Solar Urra",      TipoNodo.SOLAR,          "Andina",  "Cordoba",        50,  35,  20, 2021)
        eolico = nodo("Parque Eolico Guajira",  TipoNodo.EOLICA,         "Caribe",  "La Guajira",    200, 150,  18, 2023)

        bog  = ciudad("Bogota",       "Cundinamarca",  8500000, 1538)
        med  = ciudad("Medellin",     "Antioquia",     4500000, 1675)
        cali = ciudad("Cali",         "Valle",         3500000, 1536)
        baq  = ciudad("Barranquilla", "Atlantico",     2500000, 1629)
        val  = ciudad("Valledupar",   "Cesar",         1200000, 1851)

        arista(guri,  bog,  0.0120, 1200, 2.1, "Alta tension 500kV",  1992)
        arista(itago, med,  0.0090, 2400, 1.8, "Alta tension 500kV",  2022)
        arista(chivor,bog,  0.0110, 1000, 2.3, "Alta tension 230kV",  1978)
        arista(termo, baq,  0.0250,  900, 3.5, "Alta tension 230kV",  2001)
        arista(solar, cali, 0.0180,  100, 1.2, "Media tension 115kV", 2021)
        arista(eolico,baq,  0.0150,  250, 2.0, "Alta tension 230kV",  2023)
        arista(eolico,val,  0.0130,  200, 1.9, "Alta tension 230kV",  2023)
        arista(bog,   med,  0.0200,  500, 4.0, "Alta tension 230kV",  1985)
        arista(med,   cali, 0.0190,  400, 3.8, "Alta tension 230kV",  1988)
        arista(baq,   val,  0.0160,  300, 2.5, "Media tension 115kV", 2005)
        arista(bog,   val,  0.0220,  350, 4.5, "Alta tension 230kV",  2010)

        # Transacciones generadoras
        for anio in [2022, 2023, 2024, 2025]:
            tx_nodo(itago,  anio, 1, 720000+anio*100,  32000000+anio*500000)
            tx_nodo(chivor, anio, 1, 580000+anio*80,   25000000+anio*400000)
            tx_nodo(guri,   anio, 1, 620000+anio*90,   27000000+anio*450000)
            tx_nodo(termo,  anio, 1, 510000+anio*60,   45000000+anio*600000)
            tx_nodo(solar,  anio, 1, 25000+anio*200,     500000+anio*5000)
            tx_nodo(eolico, anio, 1, 108000+anio*500,  1900000+anio*20000)

        # Transacciones ciudades
        for anio in [2022, 2023, 2024, 2025]:
            tx_nodo(bog,  anio, 1, 6200000+anio*10000, 496000000+anio*1000000, "Consumo mensual Bogota")
            tx_nodo(med,  anio, 1, 3400000+anio*5000,  272000000+anio*500000,  "Consumo mensual Medellin")
            tx_nodo(cali, anio, 1, 2600000+anio*3000,  208000000+anio*300000,  "Consumo mensual Cali")
            tx_nodo(baq,  anio, 1, 1900000+anio*2000,  152000000+anio*200000,  "Consumo mensual Barranquilla")
            tx_nodo(val,  anio, 1,  870000+anio*1000,   69600000+anio*100000,  "Consumo mensual Valledupar")

        print("Datos de demostración cargados.")

    # ============================================================
    #  DASHBOARD MATPLOTLIB
    # ============================================================

    def mostrar_dashboard(self, anio_desde=None, anio_hasta=None):
        if not self.nodos:
            print("Sin datos para mostrar."); return

        from collections import defaultdict

        # --- recolectar datos ---
        generadoras = [n for n in self.nodos.values() if n.tipo != TipoNodo.CIUDAD]
        ciudades    = [n for n in self.nodos.values() if n.tipo == TipoNodo.CIUDAD]

        # capacidad por tipo
        cap_por_tipo = defaultdict(float)
        for n in generadoras:
            cap_por_tipo[TIPO_NOMBRE[n.tipo]] += n.capacidad_mw

        # transacciones filtradas por año
        def tx_filtradas(lista):
            return [t for t in lista
                    if (anio_desde is None or t.anio >= anio_desde)
                    and (anio_hasta is None or t.anio <= anio_hasta)]

        # energía anual por generadora
        energia_anual = defaultdict(lambda: defaultdict(float))
        for n in generadoras:
            for t in tx_filtradas(n.transacciones):
                energia_anual[n.nombre][t.anio] += t.energia_kwh

        # consumo anual por ciudad
        consumo_anual = defaultdict(lambda: defaultdict(float))
        for n in ciudades:
            for t in tx_filtradas(n.transacciones):
                consumo_anual[n.nombre][t.anio] += t.energia_kwh

        # costo transmisión por línea
        costos_lineas = {f"{a.id_origen}→{a.id_destino}": a.costo_transmision
                         for a in self.aristas.values()}

        # generación vs consumo total
        gen_total = sum(n.generacion_mw for n in generadoras)
        con_total = sum(n.consumo_kwh   for n in ciudades) / 1000  # -> MWh

        # años disponibles
        todos_anios = sorted(set(
            t.anio for n in self.nodos.values() for t in n.transacciones
            if (anio_desde is None or t.anio >= anio_desde)
            and (anio_hasta is None or t.anio <= anio_hasta)
        ))

        # --- figura principal ---
        fig = plt.figure(figsize=(18, 12), facecolor="#1a1a2e")
        fig.suptitle("PEO-E  |  Sistema de Distribución Eléctrica Colombia",
                     fontsize=16, color="white", fontweight="bold", y=0.98)

        gs = gridspec.GridSpec(3, 3, figure=fig,
                               hspace=0.45, wspace=0.35,
                               left=0.06, right=0.97,
                               top=0.93, bottom=0.07)

        ax_style = dict(facecolor="#16213e", labelcolor="white",
                        titlecolor="white")

        def estilizar(ax, titulo):
            ax.set_facecolor("#16213e")
            ax.set_title(titulo, color="white", fontsize=10, pad=8)
            ax.tick_params(colors="white")
            ax.xaxis.label.set_color("white")
            ax.yaxis.label.set_color("white")
            for spine in ax.spines.values():
                spine.set_edgecolor("#333366")

        # ---- 1. Pastel capacidad por tipo ----
        ax1 = fig.add_subplot(gs[0, 0])
        tipos = list(cap_por_tipo.keys())
        vals  = list(cap_por_tipo.values())
        colores = [TIPO_COLOR[t] for t in TipoNodo if TIPO_NOMBRE[t] in tipos]
        wedges, texts, autotexts = ax1.pie(
            vals, labels=tipos, autopct="%1.1f%%",
            colors=colores, startangle=90,
            textprops={"color": "white", "fontsize": 8}
        )
        for at in autotexts: at.set_fontsize(7)
        ax1.set_facecolor("#16213e")
        ax1.set_title("Capacidad Instalada por Tipo (MW)", color="white", fontsize=10)

        # ---- 2. Barras generación actual por planta ----
        ax2 = fig.add_subplot(gs[0, 1])
        estilizar(ax2, "Generación Actual por Planta (MW)")
        nombres_g = [n.nombre for n in generadoras]
        gen_vals  = [n.generacion_mw for n in generadoras]
        bar_cols  = [TIPO_COLOR[n.tipo] for n in generadoras]
        bars = ax2.bar(range(len(nombres_g)), gen_vals, color=bar_cols)
        ax2.set_xticks(range(len(nombres_g)))
        ax2.set_xticks(range(len(nombres_g)))
        ax2.set_xticklabels([n[:10] for n in nombres_g], rotation=35, ha='right', fontsize=7, color="white")
        ax2.set_ylabel("MW", color="white")
        for bar, val in zip(bars, gen_vals):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                     f"{val:.0f}", ha='center', va='bottom', color='white', fontsize=7)

        # ---- 3. Barras consumo ciudades ----
        ax3 = fig.add_subplot(gs[0, 2])
        estilizar(ax3, "Consumo Actual por Ciudad (KWh)")
        nombres_c = [n.nombre for n in ciudades]
        cons_vals = [n.consumo_kwh for n in ciudades]
        bars3 = ax3.bar(range(len(nombres_c)), cons_vals,
                        color=TIPO_COLOR[TipoNodo.CIUDAD])
        ax3.set_xticks(range(len(nombres_c)))
        ax3.set_xticklabels(nombres_c, rotation=35, ha='right', fontsize=7, color="white")
        ax3.set_ylabel("KWh", color="white")
        ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f"{x/1e6:.1f}M"))

        # ---- 4. Línea energía anual generadoras ----
        ax4 = fig.add_subplot(gs[1, :2])
        estilizar(ax4, "Energía Generada Anual por Planta (KWh)")
        for nombre, anios_data in energia_anual.items():
            if not anios_data: continue
            xs = sorted(anios_data.keys())
            ys = [anios_data[a] for a in xs]
            ax4.plot(xs, ys, marker='o', linewidth=2, label=nombre[:15], markersize=5)
        ax4.legend(fontsize=7, facecolor="#16213e", labelcolor="white",
                   loc="upper left", ncol=2)
        ax4.set_xlabel("Año")
        ax4.set_ylabel("KWh")
        ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f"{x/1e6:.1f}M"))
        if todos_anios:
            ax4.set_xticks(todos_anios)
            ax4.set_xticklabels([str(a) for a in todos_anios], color="white")

        # ---- 5. Línea consumo anual ciudades ----
        ax5 = fig.add_subplot(gs[1, 2])
        estilizar(ax5, "Consumo Anual por Ciudad (KWh)")
        ciudad_cols = ["#e91e63","#00bcd4","#8bc34a","#ff9800","#9c27b0"]
        for i, (nombre, anios_data) in enumerate(consumo_anual.items()):
            if not anios_data: continue
            xs = sorted(anios_data.keys())
            ys = [anios_data[a] for a in xs]
            ax5.plot(xs, ys, marker='s', linewidth=2,
                     label=nombre[:12], color=ciudad_cols[i % len(ciudad_cols)], markersize=4)
        ax5.legend(fontsize=6, facecolor="#16213e", labelcolor="white")
        ax5.set_xlabel("Año")
        ax5.set_ylabel("KWh")
        ax5.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f"{x/1e6:.1f}M"))
        if todos_anios:
            ax5.set_xticks(todos_anios)
            ax5.set_xticklabels([str(a) for a in todos_anios], color="white", fontsize=7)

        # ---- 6. Histograma costos de transmisión ----
        ax6 = fig.add_subplot(gs[2, 0])
        estilizar(ax6, "Histograma: Costos de Transmisión ($/KWh)")
        costos = [a.costo_transmision for a in self.aristas.values()]
        ax6.hist(costos, bins=8, color="#00bcd4", edgecolor="#333366")
        ax6.set_xlabel("$/KWh")
        ax6.set_ylabel("Frecuencia")

        # ---- 7. Barras costo por línea ----
        ax7 = fig.add_subplot(gs[2, 1])
        estilizar(ax7, "Costo de Transmisión por Línea ($/KWh)")
        etiquetas = list(costos_lineas.keys())
        valores   = list(costos_lineas.values())
        colores7  = plt.cm.plasma(np.linspace(0.2, 0.9, len(valores)))
        ax7.barh(range(len(etiquetas)), valores, color=colores7)
        ax7.set_yticks(range(len(etiquetas)))
        ax7.set_yticklabels(etiquetas, fontsize=7, color="white")
        ax7.set_xlabel("$/KWh")

        # ---- 8. Generación vs Consumo gauge ----
        ax8 = fig.add_subplot(gs[2, 2])
        estilizar(ax8, "Generación vs Consumo (MW)")
        categorias = ["Generación\nactual (MW)", "Consumo\n(MWh→MW)"]
        vals8 = [gen_total, con_total]
        c8    = ["#4caf50" if gen_total >= con_total else "#f44336", "#ff9800"]
        bars8 = ax8.bar(categorias, vals8, color=c8, width=0.5)
        for b, v in zip(bars8, vals8):
            ax8.text(b.get_x() + b.get_width()/2, b.get_height() + max(vals8)*0.01,
                     f"{v:,.1f}", ha='center', va='bottom', color='white', fontsize=9)

        # ---- leyenda tipos ----
        parches = [mpatches.Patch(color=TIPO_COLOR[t], label=TIPO_NOMBRE[t])
                   for t in TipoNodo]
        fig.legend(handles=parches, loc="lower center", ncol=5,
                   facecolor="#16213e", labelcolor="white", fontsize=8,
                   bbox_to_anchor=(0.5, 0.005))

        rango_txt = ""
        if anio_desde or anio_hasta:
            rango_txt = f"  |  Período: {anio_desde or '?'} – {anio_hasta or '?'}"
        fig.text(0.5, 0.955, rango_txt, ha='center', color="#aaaacc", fontsize=9)

        plt.savefig("dashboard_peoe.png", dpi=120, bbox_inches='tight',
                    facecolor=fig.get_facecolor())
        print("Dashboard guardado como: dashboard_peoe.png")
        plt.show()


# ============================================================
#  MENÚ PRINCIPAL
# ============================================================

def menu(g: GrafoElectrico):
    while True:
        print("\n--- PEO-E Menu ---")
        print("1. Nodos")
        print("2. Lineas de transmision")
        print("3. Transacciones")
        print("4. Filtrar por ano")
        print("5. Estadisticas (consola)")
        print("6. Dashboard (graficas)")
        print("7. Costo optimo MST Kruskal")
        print("8. Ruta menor costo Dijkstra")
        print("9. Persistencia")
        print("0. Salir")
        op = input("Opcion: ").strip()

        if op == "1":
            print("1.Crear 2.Modificar 3.Eliminar 4.Desactivar 5.Activar 6.Consultar 7.Listar 8.Listar activos")
            s = input("Opcion: ").strip()
            if   s == "1": g.crear_nodo()
            elif s == "2": g.modificar_nodo(int(input("ID: ")))
            elif s == "3": g.eliminar_nodo(int(input("ID: ")))
            elif s == "4": g.desactivar_nodo(int(input("ID: ")))
            elif s == "5": g.activar_nodo(int(input("ID: ")))
            elif s == "6": g.consultar_nodo(int(input("ID: ")))
            elif s == "7": g.listar_nodos(False)
            elif s == "8": g.listar_nodos(True)

        elif op == "2":
            print("1.Crear 2.Modificar 3.Eliminar 4.Desactivar 5.Consultar 6.Listar")
            s = input("Opcion: ").strip()
            if   s == "1": g.crear_arista()
            elif s == "2":
                o = int(input("Origen: ")); d = int(input("Destino: "))
                g.modificar_arista(o, d)
            elif s == "3":
                o = int(input("Origen: ")); d = int(input("Destino: "))
                g.eliminar_arista(o, d)
            elif s == "4":
                o = int(input("Origen: ")); d = int(input("Destino: "))
                g.desactivar_arista(o, d)
            elif s == "5":
                o = int(input("Origen: ")); d = int(input("Destino: "))
                g.consultar_arista(o, d)
            elif s == "6": g.listar_aristas()

        elif op == "3":
            print("1.Agregar a nodo  2.Agregar a linea")
            s = input("Opcion: ").strip()
            if   s == "1": g.agregar_transaccion_nodo(int(input("ID Nodo: ")))
            elif s == "2":
                o = int(input("Origen: ")); d = int(input("Destino: "))
                g.agregar_transaccion_arista(o, d)

        elif op == "4":
            print("1.Filtrar nodos por ano  2.Filtrar transacciones por ano")
            s = input("Opcion: ").strip()
            desde = int(input("Ano desde: "))
            hasta = int(input("Ano hasta: "))
            if   s == "1": g.filtrar_nodos_por_anio(desde, hasta)
            elif s == "2": g.filtrar_transacciones_por_anio(desde, hasta)

        elif op == "5":
            g.estadisticas_resumen()

        elif op == "6":
            print("Filtrar dashboard por ano? (Enter para todos)")
            desde_s = input("Ano desde (Enter=todos): ").strip()
            hasta_s = input("Ano hasta (Enter=todos): ").strip()
            desde = int(desde_s) if desde_s else None
            hasta = int(hasta_s) if hasta_s else None
            g.mostrar_dashboard(desde, hasta)

        elif op == "7":
            g.costo_optimo_kruskal()

        elif op == "8":
            o = int(input("ID nodo origen:  "))
            d = int(input("ID nodo destino: "))
            g.ruta_mas_corta(o, d)

        elif op == "9":
            print("1.Guardar  2.Cargar")
            s = input("Opcion: ").strip()
            arch = input("Nombre archivo (ej: datos.csv): ").strip()
            if   s == "1": g.guardar_datos(arch)
            elif s == "2": g.cargar_datos(arch)

        elif op == "0":
            print("Hasta luego.")
            break


# ============================================================
#  MAIN
# ============================================================

if __name__ == "__main__":
    g = GrafoElectrico()

    print("\nPEO-E - Programa Estadistico de Optimizacion Energetica")
    print("Ministerio de Minas y Energia - Colombia")
    print("Universidad Popular del Cesar\n")
    print("Cargar datos:")
    print("1. Desde archivo CSV")
    print("2. Datos de demostracion")
    print("3. Iniciar sin datos")
    op = input("Opcion: ").strip()

    if op == "1":
        arch = input("Nombre del archivo: ").strip()
        g.cargar_datos(arch)
    elif op == "2":
        g.cargar_datos_demo()

    menu(g)
