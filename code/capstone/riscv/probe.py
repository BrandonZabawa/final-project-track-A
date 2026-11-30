# probe.py -- measure YOUR programs on the ISS alone, before you simulate.
# Save next to test_final.py (code/capstone/riscv/). Course env active:  python probe.py
import random
import sys
from collections import Counter
sys.path.insert(0, "../../lib")              # the path the Makefile gives cocotb
from models.rv32i_model import RV32I
from env.core_env import HALT
from env.coverage import imm_i_of, imm_s_of, kind_of
from env.stimulus import Instr, random_program, random_state

random.seed(1)
it, seen = Instr(), Counter()
for _ in range(20):
    words = random_program(it, pool=random.choice([4, 8, 32]))
    iss = RV32I(words)
    iss.dmem, regs = random_state()
    iss.regs = [0] + regs[1:]
    stored = set()                       # data-memory words this program has written
    while words[iss.pc >> 2] != HALT:
        word = words[iss.pc >> 2]
        kind = kind_of(word)
        rs1, rs2 = (word >> 15) & 31, (word >> 20) & 31
        seen["instructions run"] += 1
        seen[kind] += 1
        if kind == "beq":
            taken = iss.reg(rs1) == iss.reg(rs2)
            seen["beq taken" if taken else "beq not taken"] += 1
            seen["beq taken, two different registers"] += taken and rs1 != rs2
        # --- corner counters (partner's portion, written by Claude) ---
        if kind in ("addi", "andi", "ori", "lw", "sw"):
            imm = imm_s_of(word) if kind == "sw" else imm_i_of(word)
            seen["imm at an end of its range"] += imm in (-2048, 2047)
        if kind in ("lw", "sw"):
            imm = imm_s_of(word) if kind == "sw" else imm_i_of(word)
            addr = (iss.reg(rs1) + imm) & 0xFFFFFFFF
            seen["address past word 63"] += addr >= 4 * 64
            index = (addr >> 2) % 64
            if kind == "sw":
                stored.add(index)
            else:
                seen["lw reads a word sw wrote"] += index in stored
        iss.step()
for name in ("imm at an end of its range", "address past word 63", "lw reads a word sw wrote"):
    seen[name] += 0                          # print the corners even when they are zero
for name, n in seen.items():
    print(f"{name:36s} {n:5d}")
