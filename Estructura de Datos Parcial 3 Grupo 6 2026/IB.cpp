
#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <map>
#include <unordered_map>
#include <algorithm>
#include <limits>
#include <iomanip>
#include <queue>
#include <functional>
#include <set>
#include <ctime>

using namespace std;

enum class TipoNodo {
    HIDROELECTRICA,
    TERMOELECTRICA,
    SOLAR,
    EOLICA,
    CIUDAD
};

enum class EstadoNodo {
    ACTIVO,
    INACTIVO
};

struct Transaccion {
    int    id;
    int    anio;
    int    mes;
    double energiaKWh;      // Energía transferida en KWh
    double costoTotal;       // Costo en pesos colombianos
    string descripcion;
};

struct Nodo {
    int             id;
    string          nombre;
    TipoNodo        tipo;
    EstadoNodo      estado;
    string          region;
    string          departamento;
    double          capacidadMW;         // Capacidad instalada en MW
    double          generacionActualMW;  // Solo para generadoras
    double          consumoKWh;          // Solo para ciudades
    double          costoOperacion;      // Costo de operación por MWh
    int             anioCreacion;
    vector<Transaccion> transacciones;

    Nodo() : id(0), tipo(TipoNodo::CIUDAD), estado(EstadoNodo::ACTIVO),
             capacidadMW(0), generacionActualMW(0), consumoKWh(0),
             costoOperacion(0), anioCreacion(2024) {}
};

struct Arista {
    int    idOrigen;
    int    idDestino;
    double costoTransmision;   // Costo por KWh transmitido
    double capacidadMaxMW;     // Capacidad máxima de la línea
    double perdidaPorc;        // % de pérdida en transmisión
    string tipoLinea;          // "Alta tensión", "Media tensión", etc.
    EstadoNodo estado;
    int    anioInstalacion;
    vector<Transaccion> transacciones;

    Arista() : idOrigen(0), idDestino(0), costoTransmision(0),
               capacidadMaxMW(0), perdidaPorc(0),
               estado(EstadoNodo::ACTIVO), anioInstalacion(2024) {}
};

class GrafoElectrico {
private:
    map<int, Nodo>              nodos;
    map<pair<int,int>, Arista>  aristas;   // (origen, destino) -> Arista
    int contadorNodos;
    int contadorTransacciones;

    // ---------- Helpers internos ----------

    string tipoNodoStr(TipoNodo t) const {
        switch(t) {
            case TipoNodo::HIDROELECTRICA: return "Hidroeléctrica";
            case TipoNodo::TERMOELECTRICA: return "Termoeléctrica";
            case TipoNodo::SOLAR:          return "Solar";
            case TipoNodo::EOLICA:         return "Eólica";
            case TipoNodo::CIUDAD:         return "Ciudad";
        }
        return "Desconocido";
    }

    string estadoStr(EstadoNodo e) const {
        return (e == EstadoNodo::ACTIVO) ? "ACTIVO" : "INACTIVO";
    }

    TipoNodo parseTipo(int op) {
        switch(op) {
            case 1: return TipoNodo::HIDROELECTRICA;
            case 2: return TipoNodo::TERMOELECTRICA;
            case 3: return TipoNodo::SOLAR;
            case 4: return TipoNodo::EOLICA;
            default: return TipoNodo::CIUDAD;
        }
    }

    void limpiarBuffer() {
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
    }

public:
    GrafoElectrico() : contadorNodos(0), contadorTransacciones(0) {}

    int crearNodo() {
        Nodo n;

        cout << "Nombre: ";
        limpiarBuffer();
        getline(cin, n.nombre);

        cout << "Tipo (1=Hidroeléctrica, 2=Termoeléctrica, 3=Solar, 4=Eólica, 5=Ciudad): ";
        int op; cin >> op;
        n.tipo = parseTipo(op);

        cout << "Región: ";
        limpiarBuffer();
        getline(cin, n.region);

        cout << "Departamento: ";
        getline(cin, n.departamento);

        cout << "Capacidad instalada (MW): ";
        cin >> n.capacidadMW;

        if (n.tipo != TipoNodo::CIUDAD) {
            cout << "Generación actual (MW): ";
            cin >> n.generacionActualMW;
            cout << "Costo de operación ($/MWh): ";
            cin >> n.costoOperacion;
        } else {
            cout << "Consumo actual (KWh): ";
            cin >> n.consumoKWh;
        }

        cout << "Año de creación/inauguración: ";
        cin >> n.anioCreacion;

        n.id     = ++contadorNodos;
        n.estado = EstadoNodo::ACTIVO;
        nodos[n.id] = n;

        cout << "\n✓ Nodo creado con ID: " << n.id << "\n";
        return n.id;
    }

    bool modificarNodo(int id) {
        auto it = nodos.find(id);
        if (it == nodos.end()) {
            cout << "✗ Nodo no encontrado.\n";
            return false;
        }
        Nodo& n = it->second;

        cout << "1. Nombre          [" << n.nombre << "]\n";
        cout << "2. Región          [" << n.region << "]\n";
        cout << "3. Departamento    [" << n.departamento << "]\n";
        cout << "4. Capacidad (MW)  [" << n.capacidadMW << "]\n";
        cout << "5. Generación (MW) [" << n.generacionActualMW << "]\n";
        cout << "6. Consumo (KWh)   [" << n.consumoKWh << "]\n";
        cout << "7. Costo op ($/MWh)[" << n.costoOperacion << "]\n";
        cout << "8. Año creación    [" << n.anioCreacion << "]\n";
        cout << "Opción: ";

        int op; cin >> op;
        limpiarBuffer();

        switch(op) {
            case 1: cout << "Nuevo nombre: "; getline(cin, n.nombre); break;
            case 2: cout << "Nueva región: "; getline(cin, n.region); break;
            case 3: cout << "Nuevo depto: ";  getline(cin, n.departamento); break;
            case 4: cout << "Capacidad: ";    cin >> n.capacidadMW; break;
            case 5: cout << "Generación: ";   cin >> n.generacionActualMW; break;
            case 6: cout << "Consumo: ";      cin >> n.consumoKWh; break;
            case 7: cout << "Costo op: ";     cin >> n.costoOperacion; break;
            case 8: cout << "Año: ";          cin >> n.anioCreacion; break;
            default: cout << "Opción inválida.\n"; return false;
        }
        cout << "✓ Nodo actualizado.\n";
        return true;
    }

    bool eliminarNodo(int id) {
        if (nodos.erase(id)) {
            // Eliminar aristas asociadas
            for (auto it = aristas.begin(); it != aristas.end(); ) {
                if (it->first.first == id || it->first.second == id)
                    it = aristas.erase(it);
                else
                    ++it;
            }
            cout << "✓ Nodo " << id << " eliminado.\n";
            return true;
        }
        cout << "✗ Nodo no encontrado.\n";
        return false;
    }

    bool desactivarNodo(int id) {
        auto it = nodos.find(id);
        if (it == nodos.end()) { cout << "✗ Nodo no encontrado.\n"; return false; }
        it->second.estado = EstadoNodo::INACTIVO;
        cout << "✓ Nodo " << id << " desactivado.\n";
        return true;
    }

    bool activarNodo(int id) {
        auto it = nodos.find(id);
        if (it == nodos.end()) { cout << "✗ Nodo no encontrado.\n"; return false; }
        it->second.estado = EstadoNodo::ACTIVO;
        cout << "✓ Nodo " << id << " activado.\n";
        return true;
    }

    void consultarNodo(int id) const {
        auto it = nodos.find(id);
        if (it == nodos.end()) { cout << "✗ Nodo no encontrado.\n"; return; }
        const Nodo& n = it->second;

        cout << "  ID:           " << n.id << "\n";
        cout << "  Nombre:       " << n.nombre << "\n";
        cout << "  Tipo:         " << tipoNodoStr(n.tipo) << "\n";
        cout << "  Estado:       " << estadoStr(n.estado) << "\n";
        cout << "  Región:       " << n.region << "\n";
        cout << "  Departamento: " << n.departamento << "\n";
        cout << "  Capacidad:    " << n.capacidadMW << " MW\n";
        if (n.tipo != TipoNodo::CIUDAD) {
            cout << "  Generación:   " << n.generacionActualMW << " MW\n";
            cout << "  Costo op:     $" << fixed << setprecision(2) << n.costoOperacion << "/MWh\n";
        } else {
            cout << "  Consumo:      " << n.consumoKWh << " KWh\n";
        }
        cout << "  Año creación: " << n.anioCreacion << "\n";
        cout << "  Transacciones:" << n.transacciones.size() << "\n";
    }

    bool crearArista() {

        int orig, dest;
        cout << "ID Nodo origen:  "; cin >> orig;
        cout << "ID Nodo destino: "; cin >> dest;

        if (nodos.find(orig) == nodos.end() || nodos.find(dest) == nodos.end()) {
            cout << "✗ Nodo(s) no encontrado(s).\n";
            return false;
        }

        Arista a;
        a.idOrigen  = orig;
        a.idDestino = dest;

        cout << "Costo de transmisión ($/KWh):  "; cin >> a.costoTransmision;
        cout << "Capacidad máxima (MW):         "; cin >> a.capacidadMaxMW;
        cout << "% Pérdida en transmisión:      "; cin >> a.perdidaPorc;
        cout << "Tipo de línea (e.g. Alta tensión): ";
        limpiarBuffer();
        getline(cin, a.tipoLinea);
        cout << "Año de instalación: "; cin >> a.anioInstalacion;

        a.estado = EstadoNodo::ACTIVO;
        aristas[{orig, dest}] = a;

        cout << "✓ Línea " << orig << " → " << dest << " creada.\n";
        return true;
    }

    bool modificarArista(int orig, int dest) {
        auto it = aristas.find({orig, dest});
        if (it == aristas.end()) { cout << "✗ Arista no encontrada.\n"; return false; }
        Arista& a = it->second;

        cout << "1. Costo transmisión [" << a.costoTransmision << "]\n";
        cout << "2. Capacidad máx.   [" << a.capacidadMaxMW << "]\n";
        cout << "3. % Pérdida        [" << a.perdidaPorc << "]\n";
        cout << "4. Tipo de línea    [" << a.tipoLinea << "]\n";
        cout << "5. Año instalación  [" << a.anioInstalacion << "]\n";
        cout << "Opción: ";

        int op; cin >> op;
        limpiarBuffer();
        switch(op) {
            case 1: cout << "Nuevo costo: ";    cin >> a.costoTransmision; break;
            case 2: cout << "Nueva capacidad: "; cin >> a.capacidadMaxMW; break;
            case 3: cout << "Nuevo % pérdida: "; cin >> a.perdidaPorc; break;
            case 4: cout << "Nuevo tipo: ";     getline(cin, a.tipoLinea); break;
            case 5: cout << "Nuevo año: ";      cin >> a.anioInstalacion; break;
            default: return false;
        }
        cout << "✓ Línea actualizada.\n";
        return true;
    }

    bool eliminarArista(int orig, int dest) {
        if (aristas.erase({orig, dest})) {
            cout << "✓ Línea eliminada.\n";
            return true;
        }
        cout << "✗ Línea no encontrada.\n";
        return false;
    }

    bool desactivarArista(int orig, int dest) {
        auto it = aristas.find({orig, dest});
        if (it == aristas.end()) { cout << "✗ Línea no encontrada.\n"; return false; }
        it->second.estado = EstadoNodo::INACTIVO;
        cout << "✓ Línea desactivada.\n";
        return true;
    }

    void consultarArista(int orig, int dest) const {
        auto it = aristas.find({orig, dest});
        if (it == aristas.end()) { cout << "✗ Línea no encontrada.\n"; return; }
        const Arista& a = it->second;

        cout << "  Línea:     " << a.idOrigen << " → " << a.idDestino << "\n";
        cout << "  Costo:     $" << fixed << setprecision(4) << a.costoTransmision << "/KWh\n";
        cout << "  Capacidad: " << a.capacidadMaxMW << " MW\n";
        cout << "  Pérdida:   " << a.perdidaPorc << " %\n";
        cout << "  Tipo:      " << a.tipoLinea << "\n";
        cout << "  Estado:    " << estadoStr(a.estado) << "\n";
        cout << "  Año inst.: " << a.anioInstalacion << "\n";
    }

    void agregarTransaccionNodo(int idNodo) {
        auto it = nodos.find(idNodo);
        if (it == nodos.end()) { cout << "✗ Nodo no encontrado.\n"; return; }

        Transaccion t;
        t.id = ++contadorTransacciones;
        cout << "Año: ";  cin >> t.anio;
        cout << "Mes (1-12): "; cin >> t.mes;
        cout << "Energía (KWh): "; cin >> t.energiaKWh;
        cout << "Costo total ($): "; cin >> t.costoTotal;
        limpiarBuffer();
        cout << "Descripción: "; getline(cin, t.descripcion);

        it->second.transacciones.push_back(t);
        cout << "✓ Transacción registrada (ID=" << t.id << ").\n";
    }

    void agregarTransaccionArista(int orig, int dest) {
        auto it = aristas.find({orig, dest});
        if (it == aristas.end()) { cout << "✗ Línea no encontrada.\n"; return; }

        Transaccion t;
        t.id = ++contadorTransacciones;
        cout << "Año: ";  cin >> t.anio;
        cout << "Mes (1-12): "; cin >> t.mes;
        cout << "Energía (KWh): "; cin >> t.energiaKWh;
        cout << "Costo total ($): "; cin >> t.costoTotal;
        limpiarBuffer();
        cout << "Descripción: "; getline(cin, t.descripcion);

        it->second.transacciones.push_back(t);
        cout << "✓ Transacción registrada (ID=" << t.id << ").\n";
    }

    void filtrarNodosPorAnio(int anioDesde, int anioHasta) const {
        int count = 0;
        for (const auto& [id, n] : nodos) {
            if (n.anioCreacion >= anioDesde && n.anioCreacion <= anioHasta) {
                cout << "  [" << setw(3) << n.id << "] "
                     << setw(25) << left << n.nombre
                     << " | " << tipoNodoStr(n.tipo)
                     << " | " << estadoStr(n.estado)
                     << " | " << n.anioCreacion << "\n";
                count++;
            }
        }
        if (count == 0) cout << "  Sin resultados.\n";
        cout << "  Total: " << count << " nodos\n";
    }

    void filtrarTransaccionesPorAnio(int anioDesde, int anioHasta) const {
        double totalEnergia = 0, totalCosto = 0;

        for (const auto& [id, n] : nodos) {
            for (const auto& t : n.transacciones) {
                if (t.anio >= anioDesde && t.anio <= anioHasta) {
                    cout << "  Nodo [" << n.nombre << "] "
                         << t.anio << "/" << setw(2) << setfill('0') << t.mes << setfill(' ')
                         << " | " << t.energiaKWh << " KWh"
                         << " | $" << fixed << setprecision(2) << t.costoTotal << "\n";
                    totalEnergia += t.energiaKWh;
                    totalCosto   += t.costoTotal;
                }
            }
        }
        for (const auto& [key, a] : aristas) {
            for (const auto& t : a.transacciones) {
                if (t.anio >= anioDesde && t.anio <= anioHasta) {
                    cout << "  Línea [" << a.idOrigen << "→" << a.idDestino << "] "
                         << t.anio << "/" << setw(2) << setfill('0') << t.mes << setfill(' ')
                         << " | " << t.energiaKWh << " KWh"
                         << " | $" << fixed << setprecision(2) << t.costoTotal << "\n";
                    totalEnergia += t.energiaKWh;
                    totalCosto   += t.costoTotal;
                }
            }
        }
        cout << "  TOTAL Energía: " << totalEnergia << " KWh\n";
        cout << "  TOTAL Costo:   $" << fixed << setprecision(2) << totalCosto << "\n";
    }

    void listarNodos(bool soloActivos = false) const {
        cout << "  " << setw(4) << "ID"
             << setw(26) << left << "  Nombre"
             << setw(16) << "Tipo"
             << setw(10) << "Estado"
             << setw(12) << "Cap(MW)"
             << "Región\n";

        for (const auto& [id, n] : nodos) {
            if (soloActivos && n.estado == EstadoNodo::INACTIVO) continue;
            cout << "  " << setw(4) << n.id
                 << setw(26) << left << ("  " + n.nombre)
                 << setw(16) << tipoNodoStr(n.tipo)
                 << setw(10) << estadoStr(n.estado)
                 << setw(12) << fixed << setprecision(1) << n.capacidadMW
                 << n.region << "\n";
        }
        cout << "  Total: " << nodos.size() << " nodos\n";
    }

    void listarAristas() const {
        cout << "  " << setw(8) << "Origen"
             << setw(8) << "Destino"
             << setw(14) << "Costo($/KWh)"
             << setw(14) << "Cap.Máx(MW)"
             << setw(10) << "Pérdida%"
             << "Estado\n";

        for (const auto& [key, a] : aristas) {
            cout << "  " << setw(8) << a.idOrigen
                 << setw(8) << a.idDestino
                 << setw(14) << fixed << setprecision(4) << a.costoTransmision
                 << setw(14) << a.capacidadMaxMW
                 << setw(10) << a.perdidaPorc
                 << estadoStr(a.estado) << "\n";
        }
        cout << "  Total: " << aristas.size() << " líneas\n";
    }

    void estadisticasResumen() const {

        // Conteo por tipo
        map<TipoNodo, int> conteoTipo;
        double totalCapacidad = 0, totalGeneracion = 0, totalConsumo = 0;
        int activos = 0, inactivos = 0;

        for (const auto& [id, n] : nodos) {
            conteoTipo[n.tipo]++;
            totalCapacidad   += n.capacidadMW;
            totalGeneracion  += n.generacionActualMW;
            totalConsumo     += n.consumoKWh;
            if (n.estado == EstadoNodo::ACTIVO) activos++;
            else inactivos++;
        }

        cout << "\n  [ NODOS ]\n";
        cout << "  Total nodos:          " << nodos.size() << "\n";
        cout << "  Activos:              " << activos << "\n";
        cout << "  Inactivos:            " << inactivos << "\n";
        cout << "  Hidroeléctricas:      " << conteoTipo[TipoNodo::HIDROELECTRICA] << "\n";
        cout << "  Termoeléctricas:      " << conteoTipo[TipoNodo::TERMOELECTRICA] << "\n";
        cout << "  Solares:              " << conteoTipo[TipoNodo::SOLAR] << "\n";
        cout << "  Eólicas:              " << conteoTipo[TipoNodo::EOLICA] << "\n";
        cout << "  Ciudades:             " << conteoTipo[TipoNodo::CIUDAD] << "\n";

        cout << "\n  [ CAPACIDAD Y GENERACIÓN ]\n";
        cout << "  Cap. total instalada: " << fixed << setprecision(2) << totalCapacidad << " MW\n";
        cout << "  Generación actual:    " << fixed << setprecision(2) << totalGeneracion << " MW\n";
        cout << "  Consumo total:        " << fixed << setprecision(2) << totalConsumo << " KWh\n";

        // Estadísticas de aristas
        double sumaCosto = 0, minCosto = 1e18, maxCosto = 0;
        for (const auto& [key, a] : aristas) {
            sumaCosto += a.costoTransmision;
            if (a.costoTransmision < minCosto) minCosto = a.costoTransmision;
            if (a.costoTransmision > maxCosto) maxCosto = a.costoTransmision;
        }
        double promCosto = aristas.empty() ? 0 : sumaCosto / aristas.size();

        cout << "\n  [ LÍNEAS DE TRANSMISIÓN ]\n";
        cout << "  Total líneas:         " << aristas.size() << "\n";
        if (!aristas.empty()) {
            cout << "  Costo mínimo:         $" << fixed << setprecision(4) << minCosto << "/KWh\n";
            cout << "  Costo máximo:         $" << fixed << setprecision(4) << maxCosto << "/KWh\n";
            cout << "  Costo promedio:       $" << fixed << setprecision(4) << promCosto << "/KWh\n";
        }

        // Histograma ASCII por tipo de generadora
        cout << "\n  [ DISTRIBUCIÓN POR TIPO (Capacidad MW) ]\n";
        vector<pair<string,double>> barras = {
            {"Hidroeléctr.", 0}, {"Termoeléct. ", 0},
            {"Solar       ", 0}, {"Eólica      ", 0}, {"Ciudad      ", 0}
        };
        for (const auto& [id, n] : nodos) {
            int idx = (int)n.tipo;
            if (idx < 5) barras[idx].second += n.capacidadMW;
        }
        double maxCap = 1;
        for (auto& b : barras) if (b.second > maxCap) maxCap = b.second;

        for (auto& [etiq, val] : barras) {
            int barLen = (int)((val / maxCap) * 30);
            cout << "  " << etiq << " |" << string(barLen, '#')
                 << "  " << fixed << setprecision(1) << val << " MW\n";
        }

    }

    //  ALGORITMO DE ÁRBOL DE EXPANSIÓN MÍNIMA (Kruskal)
    //  para calcular el costo óptimo de distribución

    struct UnionFind {
        map<int,int> padre, rango;
        void init(const vector<int>& ids) {
            for (int id : ids) { padre[id] = id; rango[id] = 0; }
        }
        int find(int x) {
            if (padre[x] != x) padre[x] = find(padre[x]);
            return padre[x];
        }
        bool unite(int x, int y) {
            int px = find(x), py = find(y);
            if (px == py) return false;
            if (rango[px] < rango[py]) swap(px, py);
            padre[py] = px;
            if (rango[px] == rango[py]) rango[px]++;
            return true;
        }
    };

    void costoOptimoDistribucion() const {

        if (nodos.empty() || aristas.empty()) {
            cout << "  Insuficientes datos para calcular.\n";
            return;
        }

        // Construir lista de aristas activas ordenadas por costo
        vector<tuple<double,int,int>> edgeList;
        for (const auto& [key, a] : aristas) {
            if (a.estado == EstadoNodo::ACTIVO) {
                edgeList.emplace_back(a.costoTransmision, a.idOrigen, a.idDestino);
            }
        }
        sort(edgeList.begin(), edgeList.end());

        // Nodos activos
        vector<int> ids;
        for (const auto& [id, n] : nodos)
            if (n.estado == EstadoNodo::ACTIVO) ids.push_back(id);

        UnionFind uf;
        uf.init(ids);

        double costoTotal = 0;
        int aristasUsadas = 0;
        vector<pair<int,int>> mst;

        cout << "\n  Líneas incluidas en la red óptima:\n";

        for (auto& [costo, orig, dest] : edgeList) {
            if (uf.unite(orig, dest)) {
                costoTotal += costo;
                aristasUsadas++;
                mst.push_back({orig, dest});

                string nOrig = nodos.count(orig) ? nodos.at(orig).nombre : "?";
                string nDest = nodos.count(dest) ? nodos.at(dest).nombre : "?";

                cout << "  " << setw(20) << left << nOrig
                     << " → " << setw(20) << nDest
                     << " $" << fixed << setprecision(4) << costo << "/KWh\n";
            }
        }

        cout << "\n  Líneas en MST:          " << aristasUsadas << "\n";
        cout << "  Costo total acumulado:  $" << fixed << setprecision(4) << costoTotal << "/KWh\n";
        cout << "  Nodos cubiertos:        " << ids.size() << "\n";

        // Verificar conectividad
        set<int> componentes;
        for (int id : ids) componentes.insert(uf.find(id));
        if (componentes.size() > 1)
            cout << "\n  ⚠ ADVERTENCIA: El grafo no es conexo.\n"
                 << "    Hay " << componentes.size() << " componentes desconectadas.\n";
        else
            cout << "\n  ✓ Red completamente conectada con costo mínimo.\n";

    }

    void rutaMasCorta(int origen, int destino) const {

        if (!nodos.count(origen) || !nodos.count(destino)) {
            cout << "✗ Nodo(s) no encontrado(s).\n"; return;
        }

        // Construir lista de adyacencia
        map<int, vector<pair<int,double>>> adj;
        for (const auto& [key, a] : aristas) {
            if (a.estado == EstadoNodo::ACTIVO) {
                adj[a.idOrigen].emplace_back(a.idDestino, a.costoTransmision);
                adj[a.idDestino].emplace_back(a.idOrigen, a.costoTransmision); // no dirigido
            }
        }

        // Dijkstra
        map<int,double> dist;
        map<int,int>    prev;
        for (const auto& [id,n] : nodos) { dist[id] = 1e18; prev[id] = -1; }
        dist[origen] = 0;

        priority_queue<pair<double,int>, vector<pair<double,int>>, greater<>> pq;
        pq.push({0, origen});

        while (!pq.empty()) {
            auto [d, u] = pq.top(); pq.pop();
            if (d > dist[u]) continue;
            for (auto [v, w] : adj[u]) {
                if (dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w;
                    prev[v] = u;
                    pq.push({dist[v], v});
                }
            }
        }

        if (dist[destino] >= 1e17) {
            cout << "  No existe ruta entre los nodos.\n"; return;
        }

        // Reconstruir ruta
        vector<int> ruta;
        for (int cur = destino; cur != -1; cur = prev[cur]) ruta.push_back(cur);
        reverse(ruta.begin(), ruta.end());

        cout << "\n  Ruta óptima:\n  ";
        for (size_t i = 0; i < ruta.size(); i++) {
            if (nodos.count(ruta[i])) cout << nodos.at(ruta[i]).nombre;
            else cout << ruta[i];
            if (i + 1 < ruta.size()) cout << " → ";
        }
        cout << "\n\n  Costo total: $" << fixed << setprecision(4) << dist[destino] << "/KWh\n";
    }

    void guardarDatos(const string& archivo) const {
        ofstream f(archivo);
        if (!f.is_open()) { cout << "✗ No se pudo abrir " << archivo << "\n"; return; }

        // Sección nodos
        f << "[NODOS]\n";
        f << "id,nombre,tipo,estado,region,departamento,capacidadMW,generacionMW,consumoKWh,costoOp,anio\n";
        for (const auto& [id, n] : nodos) {
            f << n.id << "," << n.nombre << "," << (int)n.tipo << "," << (int)n.estado
              << "," << n.region << "," << n.departamento << "," << n.capacidadMW
              << "," << n.generacionActualMW << "," << n.consumoKWh
              << "," << n.costoOperacion << "," << n.anioCreacion << "\n";
        }

        // Sección aristas
        f << "[ARISTAS]\n";
        f << "origen,destino,costo,capacidad,perdida,tipo,estado,anio\n";
        for (const auto& [key, a] : aristas) {
            f << a.idOrigen << "," << a.idDestino << "," << a.costoTransmision
              << "," << a.capacidadMaxMW << "," << a.perdidaPorc << "," << a.tipoLinea
              << "," << (int)a.estado << "," << a.anioInstalacion << "\n";
        }

        // Sección transacciones de nodos
        f << "[TRANSACCIONES_NODOS]\n";
        f << "idNodo,idTx,anio,mes,energiaKWh,costo,descripcion\n";
        for (const auto& [id, n] : nodos) {
            for (const auto& t : n.transacciones) {
                f << n.id << "," << t.id << "," << t.anio << "," << t.mes
                  << "," << t.energiaKWh << "," << t.costoTotal
                  << "," << t.descripcion << "\n";
            }
        }

        // Sección transacciones de aristas
        f << "[TRANSACCIONES_ARISTAS]\n";
        f << "orig,dest,idTx,anio,mes,energiaKWh,costo,descripcion\n";
        for (const auto& [key, a] : aristas) {
            for (const auto& t : a.transacciones) {
                f << a.idOrigen << "," << a.idDestino << "," << t.id
                  << "," << t.anio << "," << t.mes
                  << "," << t.energiaKWh << "," << t.costoTotal
                  << "," << t.descripcion << "\n";
            }
        }

        f << "[FIN]\n";
        f.close();
        cout << "✓ Datos guardados en: " << archivo << "\n";
    }

    bool cargarDatos(const string& archivo) {
        ifstream f(archivo);
        if (!f.is_open()) { cout << "✗ No se pudo abrir " << archivo << "\n"; return false; }

        nodos.clear();
        aristas.clear();
        contadorNodos = 0;
        contadorTransacciones = 0;

        string linea, seccion;
        bool primeraLinea = true;

        while (getline(f, linea)) {
            if (linea.empty()) continue;
            if (linea[0] == '[') { seccion = linea; primeraLinea = true; continue; }
            if (primeraLinea) { primeraLinea = false; continue; } // cabecera
            if (linea == "[FIN]") break;

            istringstream ss(linea);
            string tok;
            vector<string> campos;
            while (getline(ss, tok, ',')) campos.push_back(tok);

            if (seccion == "[NODOS]" && campos.size() >= 11) {
                Nodo n;
                n.id              = stoi(campos[0]);
                n.nombre          = campos[1];
                n.tipo            = (TipoNodo)stoi(campos[2]);
                n.estado          = (EstadoNodo)stoi(campos[3]);
                n.region          = campos[4];
                n.departamento    = campos[5];
                n.capacidadMW     = stod(campos[6]);
                n.generacionActualMW = stod(campos[7]);
                n.consumoKWh      = stod(campos[8]);
                n.costoOperacion  = stod(campos[9]);
                n.anioCreacion    = stoi(campos[10]);
                nodos[n.id] = n;
                if (n.id > contadorNodos) contadorNodos = n.id;
            }
            else if (seccion == "[ARISTAS]" && campos.size() >= 8) {
                Arista a;
                a.idOrigen         = stoi(campos[0]);
                a.idDestino        = stoi(campos[1]);
                a.costoTransmision = stod(campos[2]);
                a.capacidadMaxMW   = stod(campos[3]);
                a.perdidaPorc      = stod(campos[4]);
                a.tipoLinea        = campos[5];
                a.estado           = (EstadoNodo)stoi(campos[6]);
                a.anioInstalacion  = stoi(campos[7]);
                aristas[{a.idOrigen, a.idDestino}] = a;
            }
            else if (seccion == "[TRANSACCIONES_NODOS]" && campos.size() >= 7) {
                int idN = stoi(campos[0]);
                if (nodos.count(idN)) {
                    Transaccion t;
                    t.id          = stoi(campos[1]);
                    t.anio        = stoi(campos[2]);
                    t.mes         = stoi(campos[3]);
                    t.energiaKWh  = stod(campos[4]);
                    t.costoTotal  = stod(campos[5]);
                    t.descripcion = campos[6];
                    nodos[idN].transacciones.push_back(t);
                    if (t.id > contadorTransacciones) contadorTransacciones = t.id;
                }
            }
            else if (seccion == "[TRANSACCIONES_ARISTAS]" && campos.size() >= 8) {
                int orig = stoi(campos[0]), dest = stoi(campos[1]);
                auto it = aristas.find({orig, dest});
                if (it != aristas.end()) {
                    Transaccion t;
                    t.id          = stoi(campos[2]);
                    t.anio        = stoi(campos[3]);
                    t.mes         = stoi(campos[4]);
                    t.energiaKWh  = stod(campos[5]);
                    t.costoTotal  = stod(campos[6]);
                    t.descripcion = campos[7];
                    it->second.transacciones.push_back(t);
                    if (t.id > contadorTransacciones) contadorTransacciones = t.id;
                }
            }
        }

        f.close();
        cout << "✓ Datos cargados: " << nodos.size() << " nodos, "
             << aristas.size() << " líneas.\n";
        return true;
    }

    void cargarDatosDemo() {
        // Generadoras principales de Colombia
        auto addNodo = [&](const string& nom, TipoNodo tipo, const string& reg,
                           const string& dep, double cap, double gen, double cop, int anio) {
            Nodo n;
            n.id = ++contadorNodos;
            n.nombre = nom; n.tipo = tipo; n.region = reg;
            n.departamento = dep; n.capacidadMW = cap;
            n.generacionActualMW = gen; n.costoOperacion = cop;
            n.anioCreacion = anio; n.estado = EstadoNodo::ACTIVO;
            nodos[n.id] = n;
            return n.id;
        };

        auto addCiudad = [&](const string& nom, const string& dep, double consumo, int anio) {
            Nodo n;
            n.id = ++contadorNodos;
            n.nombre = nom; n.tipo = TipoNodo::CIUDAD;
            n.departamento = dep; n.region = "Colombia";
            n.consumoKWh = consumo; n.anioCreacion = anio;
            n.estado = EstadoNodo::ACTIVO;
            nodos[n.id] = n;
            return n.id;
        };

        int guri   = addNodo("El Gurio",           TipoNodo::HIDROELECTRICA, "Andina",    "Cundinamarca",  1000, 850, 45.0, 1990);
        int itago  = addNodo("Hidroituango",        TipoNodo::HIDROELECTRICA, "Andina",    "Antioquia",     2400, 1200, 42.0, 2022);
        int chivor = addNodo("Central Chivor",      TipoNodo::HIDROELECTRICA, "Andina",    "Boyacá",         996, 800, 44.0, 1977);
        int termo  = addNodo("Termoflores",         TipoNodo::TERMOELECTRICA, "Caribe",    "Atlántico",      955, 700, 89.0, 2000);
        int solar  = addNodo("Parque Solar Urrá",   TipoNodo::SOLAR,          "Andina",    "Córdoba",         50, 35,  20.0, 2021);
        int eolico = addNodo("Parque Eólico Guajira",TipoNodo::EOLICA,        "Caribe",    "La Guajira",     200, 150, 18.0, 2023);

        int bog  = addCiudad("Bogotá",       "Cundinamarca", 8500000, 1538);
        int med  = addCiudad("Medellín",     "Antioquia",    4500000, 1675);
        int cali = addCiudad("Cali",         "Valle",        3500000, 1536);
        int baq  = addCiudad("Barranquilla", "Atlántico",    2500000, 1629);
        int val  = addCiudad("Valledupar",   "Cesar",        1200000, 1851);

        // Líneas de transmisión
        auto addArista = [&](int o, int d, double costo, double cap, double perd,
                              const string& tipo, int anio) {
            Arista a;
            a.idOrigen = o; a.idDestino = d;
            a.costoTransmision = costo; a.capacidadMaxMW = cap;
            a.perdidaPorc = perd; a.tipoLinea = tipo;
            a.anioInstalacion = anio; a.estado = EstadoNodo::ACTIVO;
            aristas[{o, d}] = a;
        };

        addArista(guri,   bog,  0.0120, 1200, 2.1, "Alta tensión 500kV", 1992);
        addArista(itago,  med,  0.0090, 2400, 1.8, "Alta tensión 500kV", 2022);
        addArista(chivor, bog,  0.0110, 1000, 2.3, "Alta tensión 230kV", 1978);
        addArista(termo,  baq,  0.0250, 900,  3.5, "Alta tensión 230kV", 2001);
        addArista(solar,  cali, 0.0180, 100,  1.2, "Media tensión 115kV",2021);
        addArista(eolico, baq,  0.0150, 250,  2.0, "Alta tensión 230kV", 2023);
        addArista(eolico, val,  0.0130, 200,  1.9, "Alta tensión 230kV", 2023);
        addArista(bog,    med,  0.0200, 500,  4.0, "Alta tensión 230kV", 1985);
        addArista(med,    cali, 0.0190, 400,  3.8, "Alta tensión 230kV", 1988);
        addArista(baq,    val,  0.0160, 300,  2.5, "Media tensión 115kV",2005);
        addArista(bog,    val,  0.0220, 350,  4.5, "Alta tensión 230kV", 2010);

        // Transacciones de ejemplo
        auto addTxNodo = [&](int id, int anio, int mes, double kwh, double costo) {
            Transaccion t;
            t.id = ++contadorTransacciones;
            t.anio = anio; t.mes = mes;
            t.energiaKWh = kwh; t.costoTotal = costo;
            t.descripcion = "Generación mensual";
            nodos[id].transacciones.push_back(t);
        };

        addTxNodo(itago, 2023, 1,  720000, 32400000);
        addTxNodo(itago, 2023, 2,  690000, 31050000);
        addTxNodo(itago, 2024, 1,  850000, 38250000);
        addTxNodo(bog,   2023, 1, 6200000, 496000000);
        addTxNodo(bog,   2024, 1, 6500000, 520000000);
        addTxNodo(val,   2024, 1,  900000, 72000000);
        addTxNodo(val,   2025, 1,  950000, 76000000);

        cout << "✓ Datos de demostración cargados.\n";
    }
};

void menuPrincipal(GrafoElectrico& g) {
    int op;
    do {
        cout << "\n";
                                                            cout << "  Opción: ";
        cin >> op;

        switch(op) {
        // -------- NODOS --------
        case 1: {
            int sub;
            cout << "\n  1.Crear  2.Modificar  3.Eliminar  4.Desactivar  5.Activar  6.Consultar  7.Listar todos  8.Listar activos\n";
            cout << "  Opción: "; cin >> sub;
            switch(sub) {
                case 1: g.crearNodo(); break;
                case 2: { int id; cout << "ID: "; cin >> id; g.modificarNodo(id); break; }
                case 3: { int id; cout << "ID: "; cin >> id; g.eliminarNodo(id); break; }
                case 4: { int id; cout << "ID: "; cin >> id; g.desactivarNodo(id); break; }
                case 5: { int id; cout << "ID: "; cin >> id; g.activarNodo(id); break; }
                case 6: { int id; cout << "ID: "; cin >> id; g.consultarNodo(id); break; }
                case 7: g.listarNodos(false); break;
                case 8: g.listarNodos(true); break;
            }
            break;
        }
        // -------- ARISTAS --------
        case 2: {
            int sub;
            cout << "\n  1.Crear  2.Modificar  3.Eliminar  4.Desactivar  5.Consultar  6.Listar\n";
            cout << "  Opción: "; cin >> sub;
            switch(sub) {
                case 1: g.crearArista(); break;
                case 2: { int o,d; cout << "Origen: "; cin>>o; cout << "Destino: "; cin>>d; g.modificarArista(o,d); break; }
                case 3: { int o,d; cout << "Origen: "; cin>>o; cout << "Destino: "; cin>>d; g.eliminarArista(o,d); break; }
                case 4: { int o,d; cout << "Origen: "; cin>>o; cout << "Destino: "; cin>>d; g.desactivarArista(o,d); break; }
                case 5: { int o,d; cout << "Origen: "; cin>>o; cout << "Destino: "; cin>>d; g.consultarArista(o,d); break; }
                case 6: g.listarAristas(); break;
            }
            break;
        }
        // -------- TRANSACCIONES --------
        case 3: {
            int sub;
            cout << "\n  1.Agregar transacción a Nodo  2.Agregar transacción a Línea\n";
            cout << "  Opción: "; cin >> sub;
            if (sub == 1) { int id; cout << "ID Nodo: "; cin >> id; g.agregarTransaccionNodo(id); }
            else          { int o,d; cout << "Origen: "; cin>>o; cout << "Destino: "; cin>>d; g.agregarTransaccionArista(o,d); }
            break;
        }
        // -------- FILTROS --------
        case 4: {
            int sub;
            cout << "\n  1.Filtrar nodos por año  2.Filtrar transacciones por año\n";
            cout << "  Opción: "; cin >> sub;
            int desde, hasta;
            cout << "  Año desde: "; cin >> desde;
            cout << "  Año hasta: "; cin >> hasta;
            if (sub == 1) g.filtrarNodosPorAnio(desde, hasta);
            else          g.filtrarTransaccionesPorAnio(desde, hasta);
            break;
        }
        // -------- ESTADÍSTICAS --------
        case 5: g.estadisticasResumen(); break;
        // -------- MST --------
        case 6: g.costoOptimoDistribucion(); break;
        // -------- DIJKSTRA --------
        case 7: {
            int o, d;
            cout << "  ID nodo origen:  "; cin >> o;
            cout << "  ID nodo destino: "; cin >> d;
            g.rutaMasCorta(o, d);
            break;
        }
        // -------- PERSISTENCIA --------
        case 8: {
            int sub;
            cout << "\n  1.Guardar  2.Cargar\n  Opción: "; cin >> sub;
            string arch;
            cout << "  Nombre archivo (ej: datos.csv): ";
            cin.ignore(); getline(cin, arch);
            if (sub == 1) g.guardarDatos(arch);
            else          g.cargarDatos(arch);
            break;
        }
        case 0: cout << "\n  ¡Hasta luego!\n\n"; break;
        default: cout << "  Opción inválida.\n";
        }

    } while (op != 0);
}

int main() {
    GrafoElectrico sistema;



    cout << "  ¿Desea cargar datos?\n";
    cout << "  1. Cargar desde archivo\n";
    cout << "  2. Cargar datos de demostración\n";
    cout << "  3. Iniciar sin datos\n";
    cout << "  Opción: ";

    int inicio; cin >> inicio;
    if (inicio == 1) {
        string arch;
        cout << "  Nombre del archivo: ";
        cin.ignore();
        getline(cin, arch);
        sistema.cargarDatos(arch);
    } else if (inicio == 2) {
        sistema.cargarDatosDemo();
    }

    menuPrincipal(sistema);
    return 0;
}
