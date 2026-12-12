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
