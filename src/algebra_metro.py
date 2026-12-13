##OPERACIONES ALGEBRAICAS sobre la red del metro de Palma
#Voy a reutilizar la carga del grafo de metro_palma.py

from itertools import combinations
from metro_palma import cargar_grafo, CARPETA_DATOS

#-----------------------------------------------------------------
# 1. CONJUNTO BASE: P(E*), todas las redes posibles
#-----------------------------------------------------------------
g = cargar_grafo(CARPETA_DATOS / "estaciones.csv", CARPETA_DATOS / "conexiones.csv")
V = list(g.cabeza) # las 17 estaciones de la red

#NUEVO CONCEPTO: FROZENSET
#Necesito crear un conjuto dentro de otro conjunto...
## En Python un set no puede guardarse dentro de otro set, asi que voy a utilizar
#un frozenset: un conjunto congeladom que no se puede modificar. 

#Un tramo es un par de estaciones sin orden, {a,b} -> frozenset({a,b})

def tramo(a,b):
    return frozenset((a,b))

#E* : todos los tramos posibles entre estaciones diferentes
E_estrella = frozenset(tramo(a,b) for a,b in combinations(V,2) )

#R_actual: conjunto de tramos que forman la red actual del metro, 
#recorriendo la lista de cada estación.
R_actual = frozenset(tramo(a, arista.destino) for a in V for arista in g.vecinos (a))

#Redes de referencia, a partir del atributo lineas de cada nodo
M1 = frozenset(tramo(a, ar.destino) for a in V for ar in g.vecinos(a) if "M1" in ar.lineas)
M2 = frozenset(tramo(a, ar.destino) for a in V for ar in g.vecinos(a) if "M2" in ar.lineas)
T = M1 & M2 #Tronco común
rama_M1 = M1 - M2
rama_M2 = M2 - M1
VACIA = frozenset() #red vacía

print("=== 1. CONJUNTO BASE: P(E*) ===")

print(f"|V| = {len(V)} estaciones")
print(f"|E*| = {len(E_estrella)} tramos posibles")
print(f"|R_actual| = {len(R_actual)} tramos de la red actual")
print(f"¿R_actual ⊆ E*? {R_actual <= E_estrella}")
print(f"|M1| = {len(M1)} tramos de la línea M1")
print(f"|M2| = {len(M2)} tramos de la línea M2")
print(f"|T| = {len(T)} tramos del tronco común")
print(f"|P(E*)| = 2^{len(E_estrella)} = {2 ** len(E_estrella):.2e} redes posibles")

#-----------------------------------------------------------------
# 2. OPERACIONES ALGEBRAICAS sobre redes
#-----------------------------------------------------------------
#Para mostar una red de forma legible {JV.SC, PE-JV}
def mostrar(red):
    nombres = sorted("-".join(sorted(t, key = V.index)) for t in red)
    return "{" + ", ".join(nombres) + "}" if red else "∅"

#cada función recibe dos redes R y A y devuelve otra red
def union(R, A): return R | A           #añade los tramos de A a R
def diferencia(R, A): return R - A      #elimina los tramos de A de R
def interseccion(R, A): return R & A    #consultar tramos que están en R y en A
def dif_simetrica(R, A): return R ^ A   #tramos que están en R o en A pero no en ambos (interruptor)

#EJEMPLOS
nuevo = frozenset({tramo("SFV", "SF")})                          #tramo hipotético
cambio_M2 = frozenset({tramo("SC", "SF"), tramo("SFV", "SF")})   #lista de cambios

print("\n=== 2. OPERACIONES ===")
print(f"Añadir SFV-SF:   |R_actual ∪ A| = {len(union(R_actual, nuevo))}")
print(f"Añadir PE-JV:    |R_actual ∪ A| = {len(union(R_actual, {tramo('PE', 'JV')}))}")
print(f"Eliminar SC-SF:  |R_actual − A| = {len(diferencia(R_actual, {tramo('SC', 'SF')}))}")
print(f"M1 − M2 = {len(diferencia(M1, M2))} tramos | M2 − M1 = {len(diferencia(M2, M1))} tramos"
      f" | ¿iguales? {diferencia(M1, M2) == diferencia(M2, M1)}")
print(f"M1 ∩ M2 = {mostrar(interseccion(M1, M2))}")

modificada = dif_simetrica(R_actual, cambio_M2)
print(f"Modificar rama M2: |R_actual Δ A| = {len(modificada)}")
print(f"Deshacer: ¿(R_actual Δ A) Δ A = R_actual? {dif_simetrica(modificada, cambio_M2) == R_actual}")

#PRODUCTO BOOLEANO DE MATRICES

#Matriz booleana 17x17 de una red (como la x_ab del análisis booleano)
def matriz(red):
    return {a: {b: int(tramo(a, b) in red) if a != b else 0 for b in V} for a in V}

#(X ⊙ Y)_ab = OR de (X_ak AND Y_kb) para todas las estaciones intermedias k
def producto_booleano(X, Y):
    return {a: {b: int(any(X[a][k] and Y[k][b] for k in V)) for b in V} for a in V}

X = matriz(R_actual)
X_M1, X_M2 = matriz(M1), matriz(M2)
I = {a: {b: int(a == b) for b in V} for a in V}     #matriz identidad
CEROS = matriz(VACIA)                               #matriz de ceros

X2 = producto_booleano(X, X)     #rutas de 2 tramos
X3 = producto_booleano(X2, X)    #rutas de 3 tramos
print(f"Rutas de 2 tramos: (X.X)_PE,SC = {X2['PE']['SC']} | (X.X)_PE,SFV = {X2['PE']['SFV']}")
print(f"Rutas de 3 tramos: (X.X.X)_PE,SFV = {X3['PE']['SFV']}")

# ===============================================================
# 3. PROPIEDADES: comprobación automática sobre redes de prueba
# ===============================================================
#Redes de prueba: las de referencia + TODAS las que se forman con 4 tramos (P(U), 16 redes)
U = [tramo("PE", "JV"), tramo("JV", "SC"), tramo("SC", "SF"), tramo("SFV", "SF")]
P_U = [frozenset(c) for n in range(len(U) + 1) for c in combinations(U, n)]
referencia = [VACIA, T, M1, M2, rama_M1, rama_M2, R_actual, E_estrella, nuevo, cambio_M2]
redes_prueba = list(dict.fromkeys(referencia + P_U))     #quita repetidos

#Matrices de prueba para el producto booleano
matrices_prueba = [CEROS, I, X, X_M1, X_M2, matriz(T)]

#¿El resultado pertenece al conjunto? (para comprobar el cierre)
def es_red(r):
    return r <= E_estrella

def es_matriz(m):
    return list(m) == V and all(list(m[a]) == V and set(m[a].values()) <= {0, 1} for a in V)

def propiedades(op, elementos, pertenece):
    p = {}
    p["cierre"] = all(pertenece(op(R, S)) for R in elementos for S in elementos)
    p["asociativa"] = all(op(op(R, S), Q) == op(R, op(S, Q))
                          for R in elementos for S in elementos for Q in elementos)
    p["conmutativa"] = all(op(R, S) == op(S, R) for R in elementos for S in elementos)
    #neutro: tiene que funcionar por los dos lados y con todos los elementos
    neutros = [e for e in elementos if all(op(R, e) == R and op(e, R) == R for R in elementos)]
    p["neutro"] = neutros[0] if neutros else None
    if p["neutro"] is None:
        p["inverso"] = False            #sin neutro no puede haber inverso
    else:
        e = p["neutro"]
        p["inverso"] = all(any(op(R, S) == e and op(S, R) == e for S in elementos)
                           for R in elementos)
    p["idempotente"] = all(op(R, R) == R for R in elementos)
    return p

operaciones = {
    "∪ añadir":    propiedades(union, redes_prueba, es_red),
    "− eliminar":  propiedades(diferencia, redes_prueba, es_red),
    "∩ consultar": propiedades(interseccion, redes_prueba, es_red),
    "Δ modificar": propiedades(dif_simetrica, redes_prueba, es_red),
    "⊙ rutas":     propiedades(producto_booleano, matrices_prueba, es_matriz),
}

def marca(v):
    return "✓" if v else "✗"

def nombre_neutro(e):
    if e is None:       return "✗"
    if e == VACIA:      return "∅"
    if e == E_estrella: return "E*"
    if e == I:          return "I"
    return "?"

print(f"\n=== 3. PROPIEDADES ({len(redes_prueba)} redes y {len(matrices_prueba)} matrices de prueba) ===")
print(f"{'':14}{'cierre':>8}{'asoc.':>8}{'conm.':>8}{'neutro':>8}{'inverso':>9}{'idemp.':>8}")
for nombre, p in operaciones.items():
    print(f"{nombre:14}{marca(p['cierre']):>8}{marca(p['asociativa']):>8}{marca(p['conmutativa']):>8}"
          f"{nombre_neutro(p['neutro']):>8}{marca(p['inverso']):>9}{marca(p['idempotente']):>8}")

#Contraejemplos citados en el documento
print("\nContraejemplos:")
print(f"  − asociativa: |(R_actual − M1) − T| = {len((R_actual - M1) - T)} | "
      f"|R_actual − (M1 − T)| = {len(R_actual - (M1 - T))}")
print(f"  ⊙ conmutativa: (X_M1⊙X_M2)_SFV,SF = {producto_booleano(X_M1, X_M2)['SFV']['SF']} | "
      f"(X_M2⊙X_M1)_SFV,SF = {producto_booleano(X_M2, X_M1)['SFV']['SF']}")
print(f"  ⊙ idempotente: (X⊙X)_PE,PE = {X2['PE']['PE']} | X_PE,PE = {X['PE']['PE']}")

# ===============================================================
# 4. CLASIFICACIÓN EN ESTRUCTURAS ALGEBRAICAS
# ===============================================================
def clasificar(p):
    if not (p["cierre"] and p["asociativa"]):
        return "magma (no es semigrupo)"
    if p["neutro"] is None:
        return "semigrupo"
    if not p["inverso"]:
        return "monoide" + (" conmutativo" if p["conmutativa"] else " no conmutativo")
    return "grupo abeliano" if p["conmutativa"] else "grupo"

print("\n=== 4. CLASIFICACIÓN ===")
for nombre, p in operaciones.items():
    print(f"{nombre:14} -> {clasificar(p)}")

##¿es un anillo?
#Anillo (P(E*), Δ, ∩): Δ grupo abeliano + ∩ asociativa + ∩ distributiva respecto a Δ
distributiva = all(R & (S ^ Q) == (R & S) ^ (R & Q)
                   for R in redes_prueba for S in redes_prueba for Q in redes_prueba)
es_anillo = (clasificar(operaciones["Δ modificar"]) == "grupo abeliano"
             and operaciones["∩ consultar"]["asociativa"] and distributiva)
print(f"\n¿∩ distributiva respecto a Δ? {distributiva}")
print(f"¿(P(E*), Δ, ∩) es un anillo? {es_anillo}")

#¿Y con ∪ como suma? (P(E*), ∪) no es grupo, así que no puede ser anillo
print(f"¿(P(E*), ∪, ∩) es un anillo? {clasificar(operaciones['∪ añadir']) == 'grupo abeliano'}")

#¿es un cuerpo?
#¿Cuerpo? Cada red ≠ ∅ necesitaría un inverso para ∩ (R ∩ S = E*)
sin_inverso = [R for R in redes_prueba if R != VACIA
               and not any(R & S == E_estrella for S in redes_prueba)]
print(f"Redes ≠ ∅ sin inverso para ∩: {len(sin_inverso)} (por ejemplo M1: {M1 in sin_inverso})")
print(f"Divisores de cero: rama M1 ∩ rama M2 = {mostrar(rama_M1 & rama_M2)} "
      f"(con |rama M1| = {len(rama_M1)} y |rama M2| = {len(rama_M2)})")
print(f"¿Es un cuerpo? {len(sin_inverso) == 0}")


# ===============================================================
# 5. ORDEN DEL GRUPO, SUBGRUPOS, LAGRANGE Y TABLA DE CAYLEY
# ===============================================================
orden_grupo = 2 ** len(E_estrella)

def orden_elemento(R):
    #nº de veces que hay que aplicar R (con Δ) para llegar al neutro ∅
    actual, n = R, 1
    while actual != VACIA:
        actual = actual ^ R
        n += 1
    return n

def todas_las_redes(tramos):
    #P(tramos): todos los subconjuntos
    tramos = list(tramos)
    return [frozenset(c) for n in range(len(tramos) + 1) for c in combinations(tramos, n)]

def es_subgrupo(H):
    H = set(H)
    tiene_neutro = VACIA in H
    cerrado = all((R ^ S) in H for R in H for S in H)
    inversos = all(R in H for R in H)          #el inverso de R es la propia R
    return tiene_neutro and cerrado and inversos

print("\n=== 5. ORDEN Y SUBGRUPOS ===")
print(f"Orden del grupo (P(E*), Δ) = 2^{len(E_estrella)}")
print(f"Orden de ∅ = {orden_elemento(VACIA)} | orden de M1 = {orden_elemento(M1)} | "
      f"orden de R_actual = {orden_elemento(R_actual)}")

P_T, P_M1 = todas_las_redes(T), todas_las_redes(M1)
H = [VACIA, M1, M2]
print(f"¿P(T) es subgrupo? {es_subgrupo(P_T)}  (orden {len(P_T)})")
print(f"¿P(M1) es subgrupo? {es_subgrupo(P_M1)}  (orden {len(P_M1)})")
print(f"¿{{∅, M1, M2}} es subgrupo? {es_subgrupo(H)}  -> M1 Δ M2 tiene {len(M1 ^ M2)} tramos y no está en H")

print("\nTeorema de Lagrange: el orden del subgrupo divide al orden del grupo")
for nombre, n_tramos in [("P(T)", len(T)), ("P(M1)", len(M1)), ("P(R_actual)", len(R_actual))]:
    orden_sub = 2 ** n_tramos
    print(f"  {nombre:12} orden 2^{n_tramos:<3} ¿divide a 2^136? {orden_grupo % orden_sub == 0}"
          f"  cociente = 2^{len(E_estrella) - n_tramos}")
print(f"  {{∅, M1, M2}} orden 3     ¿divide a 2^136? {orden_grupo % 3 == 0}")


#Tabla de Cayley del tronco común
a, b = frozenset({tramo("PE", "JV")}), frozenset({tramo("JV", "SC")})
elementos = {"∅": VACIA, "a": a, "b": b, "T": T}
nombre_de = {red: n for n, red in elementos.items()}

print("\nTabla de Cayley de P(T) con Δ   (a = PE-JV, b = JV-SC)")
print("  Δ | " + "  ".join(elementos))
for n1, r1 in elementos.items():
    print(f"  {n1} | " + "  ".join(nombre_de[r1 ^ r2] for r2 in elementos.values()))


redes_T = list(elementos.values())
diagonal_vacia = all(R ^ R == VACIA for R in redes_T)
simetrica = all(R ^ S == S ^ R for R in redes_T for S in redes_T)
cuadrado_latino = all(len({R ^ S for S in redes_T}) == 4 for R in redes_T)
ordenes = {n: orden_elemento(r) for n, r in elementos.items()}
print(f"¿Diagonal llena de ∅? {diagonal_vacia} | ¿Simétrica (abeliano)? {simetrica} | "
      f"¿Cada elemento una vez por fila? {cuadrado_latino}")
print(f"Orden de cada elemento: {ordenes}")
print(f"¿Grupo de Klein V4 (todos los ≠ ∅ de orden 2)? "
      f"{all(o == 2 for n, o in ordenes.items() if n != '∅')}")

#Subgrupos de P(T): pruebo todos los subconjuntos de sus 4 elementos
print("Subgrupos de P(T):")
for n in range(1, 5):
    for sub in combinations(redes_T, n):
        if es_subgrupo(sub):
            print(f"  {{{', '.join(nombre_de[r] for r in sub)}}}  orden {n}  ¿divide a 4? {4 % n == 0}")


