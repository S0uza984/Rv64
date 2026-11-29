"""Vivacidade por bloco e por instrução (ENUNCIADO §4)."""
from ir import defs, uses
from backend_api import REGISTERS, CFG, BasicBlock, Liveness, InstructionLiveness


def _summaries(cfg, block):
    """USE(B): lidos antes de qualquer definição no bloco. DEF(B): todos os definidos."""
    use, define = set(), set()
    for ins in cfg.function.instructions[block.start:block.stop]:
        # Leituras antes da escrita, inclusive quando o destino também é fonte.
        use |= uses(ins) - define
        define |= defs(ins)
    return use, define


def solve_liveness(cfg):
    summaries = {b: _summaries(cfg, block) for b, block in cfg.blocks.items()}
    # Todos os conjuntos começam vazios, inclusive LIVEIN(entry).
    live_in = {b: set() for b in cfg.blocks}
    live_out = {b: set() for b in cfg.blocks}

    changed = True
    while changed:  # repete passagens completas até o ponto fixo
        changed = False
        for b, block in cfg.blocks.items():
            use, define = summaries[b]
            new_out = set().union(*(live_in[s] for s in block.successors))
            new_in = use | (new_out - define)
            if new_out != live_out[b] or new_in != live_in[b]:
                live_out[b], live_in[b] = new_out, new_in
                changed = True
    return Liveness(live_in, live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorne os conjuntos antes e depois de cada instrução."""
    instructions = cfg.function.instructions
    before, after = {}, {}
    for b, block in cfg.blocks.items():
        live = set(liveness.live_out[b])
        # De trás para frente: before[i] = USE(i) ∪ (after[i] − DEF(i)).
        for i in range(block.stop - 1, block.start - 1, -1):
            after[i] = set(live)
            live = uses(instructions[i]) | (live - defs(instructions[i]))
            before[i] = set(live)
    return InstructionLiveness(before, after)
