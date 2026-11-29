"""Construa LRs globais da função (componentes conexos de pontos)."""
from ir import VReg, defs


def build_live_ranges(cfg, points):
    instructions = cfg.function.instructions
    point_nodes = set()
    for i, ins in enumerate(instructions):
        for v in points.before.get(i, set()):
            point_nodes.add((i, "before", v))
        for v in points.after.get(i, set()):
            point_nodes.add((i, "after", v))
        for v in defs(ins):
            point_nodes.add((i, "after", v))

    adj = {p: set() for p in point_nodes}
    def connect(a, b):
        if a in adj and b in adj and a != b:
            adj[a].add(b); adj[b].add(a)

    # Across an instruction, preserve a value unless the instruction redefines it.
    for i, ins in enumerate(instructions):
        bset, aset = set(points.before.get(i, set())), set(points.after.get(i, set()))
        for v in bset & aset:
            if v not in defs(ins):
                connect((i,"before",v),(i,"after",v))
    # Adjacent instructions within blocks.
    for block in cfg.blocks.values():
        for i in range(block.start, block.stop-1):
            for v in set(points.after.get(i,set())) & set(points.before.get(i+1,set())):
                connect((i,"after",v),(i+1,"before",v))
    # CFG edge joins (including loops and non-textual edges).
    for block in cfg.blocks.values():
        if block.stop <= block.start: continue
        last=block.stop-1
        for s in block.successors:
            target=cfg.blocks[s].start
            for v in set(points.after.get(last,set())) & set(points.before.get(target,set())):
                connect((last,"after",v),(target,"before",v))

    result={}
    seen=set(); next_id=0
    owner=cfg.function.function
    for p in point_nodes:
        if p in seen: continue
        stack=[p]; component=[]
        seen.add(p)
        while stack:
            x=stack.pop(); component.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y); stack.append(y)
        lr=VReg(owner,next_id); next_id+=1
        for x in component: result[x]=lr
    return result
