"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS


def allocate(graph, registers=REGISTERS, *, trace=None):
    """Coloração por simplify/select.

    graph: dicionário LR -> conjunto de LRs vizinhos (não é modificado).
    registers: pool de cores (K = len(registers)).
    trace: lista opcional; recebe (LR, candidato_potencial) a cada remoção.
    Retorna: dicionário LR -> nome do registrador ou None (spill).
    """
    k = len(registers)

    #############################################################
    # PREPARAÇÃO
    # Nós que ainda não foram removidos.
    # Usamos lista para manter sempre a mesma ordem.
    active = []
    for node in graph:
        active.append(node)

    # Grau de cada nó = quantos vizinhos ele tem.
    degree = {}
    for node in graph:
        contador = 0
        for vizinho in graph[node]:
            contador += 1
        degree[node] = contador

    # Pilha com a ordem de remoção.
    stack = []

    #############################################################
    # SIMPLIFY: remove um nó por vez até não sobrar nenhum 
    while len(active) > 0:

        # Procura um nó com grau menor que K
        chosen = None
        for node in active:
            if degree[node] < k:
                chosen = node
                break

        # Se não achou, escolhe o de maior grau como candidato a spill
        if chosen is None:
            potential_spill = True
            chosen = active[0]
            for node in active:
                if degree[node] > degree[chosen]:
                    chosen = node
        else:
            potential_spill = False

        # Remove o nó escolhido
        active.remove(chosen)

        # Os vizinhos que continuam no grafo perdem um vizinho
        for vizinho in graph[chosen]:
            if vizinho in active:
                degree[vizinho] -= 1

        # Empilha e registra no trace (se o teste pediu)
        stack.append(chosen)
        if trace is not None:
            trace.append((chosen, potential_spill))

    #############################################################
    # SELECT: devolve os nós na ordem inversa e dá uma cor
    allocation = {}

    while len(stack) > 0:
        node = stack.pop()  # tira do topo da pilha

        # Cores que os vizinhos já recolocados estão usando (vizinho com spill está como None e não ocupa cor)
        cores_ocupadas = set()
        for vizinho in graph[node]:
            if vizinho in allocation:
                cor = allocation[vizinho]
                if cor is not None:
                    cores_ocupadas.add(cor)

        # Pega a primeira cor livre do pool
        cor_escolhida = None
        for registrador in registers:
            if registrador not in cores_ocupadas:
                cor_escolhida = registrador
                break

        # Se nenhuma cor sobrou, cor_escolhida continua None = spill
        allocation[node] = cor_escolhida

    return allocation
