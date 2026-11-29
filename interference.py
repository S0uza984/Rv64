"""Construção do grafo de interferência."""
from ir import defs, Move


def build_interference(cfg, points, ranges):
    graph={}
    for lr in ranges.values(): graph.setdefault(lr,set())
    def edge(a,b):
        if a is None or b is None or a==b: return
        graph.setdefault(a,set()).add(b); graph.setdefault(b,set()).add(a)

    # Clique dos valores vivos antes da primeira instrução da entrada.
    if cfg.entry is not None:
        first=cfg.blocks[cfg.entry].start
        entry_lrs={ranges[(first,"before",v)] for v in points.before.get(first,set())
                   if (first,"before",v) in ranges}
        for a in entry_lrs:
            for b in entry_lrs: edge(a,b)

    instructions=cfg.function.instructions
    for i,ins in enumerate(instructions):
        for d in defs(ins):
            dlr=ranges.get((i,"after",d))
            source_lr=None
            if isinstance(ins,Move):
                source_lr=ranges.get((i,"before",ins.src))
            for v in points.after.get(i,set()):
                vlr=ranges.get((i,"after",v))
                if vlr != dlr and vlr != source_lr:
                    edge(dlr,vlr)
    return graph
