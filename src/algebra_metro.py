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