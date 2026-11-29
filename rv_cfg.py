"""Construção do CFG sobre as instruções pseudoRV64 (ENUNCIADO §3)."""
import ir as I
from backend_api import REGISTERS, CFG, BasicBlock, Liveness

# Desvios condicionais: seguem para o destino ou para o próximo bloco textual.
BRANCHES = (I.Beq, I.Bne, I.Blt, I.Bge, I.Beqz, I.Bnez)
# Instruções após as quais um novo bloco começa.
TERMINATORS = BRANCHES + (I.Jump, I.Return)


def _leaders(instructions):
    """Índices em que um bloco começa, em ordem crescente."""
    leaders = {0}
    for index, ins in enumerate(instructions):
        if isinstance(ins, I.LabelInstr):
            leaders.add(index)
        if isinstance(ins, TERMINATORS) and index + 1 < len(instructions):
            leaders.add(index + 1)
    return sorted(leaders)


def build_cfg(function):
    instructions = function.instructions
    if not instructions:
        return CFG(function, {}, None)

    # 1. Blocos: cada líder vai até o próximo líder (exclusivo).
    starts = _leaders(instructions)
    stops = starts[1:] + [len(instructions)]
    blocks = {start: BasicBlock(start, stop) for start, stop in zip(starts, stops)}

    # 2. Label -> índice da LabelInstr (que é o ID do bloco de destino).
    #    O ID do Label não é o índice da instrução.
    label_block = {
        ins.label: index
        for index, ins in enumerate(instructions)
        if isinstance(ins, I.LabelInstr)
    }

    # 3. Sucessores conforme a última instrução de cada bloco.
    for start, block in blocks.items():
        last = instructions[block.stop - 1]
        has_next = block.stop < len(instructions)  # próximo bloco textual

        if isinstance(last, I.Return):
            continue
        if isinstance(last, I.Jump):
            block.successors.add(label_block[last.target])
        elif isinstance(last, BRANCHES):
            block.successors.add(label_block[last.target])
            if has_next:
                block.successors.add(block.stop)
        elif has_next:
            block.successors.add(block.stop)

    # 4. Predecessores espelham exatamente as mesmas arestas.
    for start, block in blocks.items():
        for successor in block.successors:
            blocks[successor].predecessors.add(start)

    return CFG(function, blocks, 0)
