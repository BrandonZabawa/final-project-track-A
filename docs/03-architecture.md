# 3. Architecture: how everything connects

The diagrams render as pictures when you view this file on GitHub (they're written in Mermaid).
Each one has a plain-text explanation underneath.

## 3.1 The big picture

```mermaid
flowchart LR
    subgraph TESTS["Test files (Python)"]
        T1[test_smoke.py]
        T2[test_final.py]
        T3[test_yours.py]
        T4[test_claude.py]
    end

    subgraph ENV["env/ (Python helpers)"]
        CE["core_env.py<br/>CoreEnv: driver + monitor + scoreboard"]
        ST["stimulus.py<br/>random program generator"]
        CV["coverage.py<br/>coverpoints and crosses"]
    end

    subgraph LIB["code/lib (from the course)"]
        ISS["models/rv32i_model.py<br/>reference model (ISS) + assembler"]
        MUT["craft_mutate/<br/>mutation harness"]
    end

    subgraph SIM["Simulator (Icarus Verilog)"]
        TOP["rv32i_top.sv"]
        CORE["rv32i_core.sv<br/>THE DESIGN UNDER TEST"]
        IM["rv32i_imem.sv<br/>instruction memory"]
        DM["rv32i_dmem.sv<br/>data memory"]
        TOP --- CORE
        TOP --- IM
        TOP --- DM
    end

    T1 -- "own checks, no env/" --> ISS
    T2 --> CE
    T3 --> CE
    T4 --> CE
    T2 --> ST
    CE --> CV
    CE -- "load programs, read state<br/>(back door)" --> SIM
    CE -- "step in lockstep" --> ISS
    ST --> ISS
    MUT -- "plants one bug at a time in<br/>rv32i_core.sv, reruns all tests" --> SIM
```

**In words:** the test files describe *what* to test. They use `CoreEnv` to load a program into the
simulated processor and to run it one instruction at a time. For every instruction, `CoreEnv` also
runs the same instruction on the Python reference model (the ISS), then compares the two. The
coverage model watches every instruction go by. Separately, the mutation harness plants one bug
at a time in `rv32i_core.sv` and reruns all the tests, to see which bugs they catch.

## 3.2 What happens for one instruction

This is the heart of the project: `CoreEnv.run()` in `env/core_env.py`.

```mermaid
sequenceDiagram
    participant Test as test (e.g. test_x0_hardwired)
    participant Env as CoreEnv.run()
    participant Cov as coverage (sample)
    participant ISS as reference model
    participant Core as simulated core

    Test->>Env: await env.run(1, "name")
    Env->>Cov: watch(word, iss): record what is about to run
    Env->>ISS: iss.step(): model runs the instruction FIRST
    Env->>Core: await RisingEdge(clk): core runs it
    Env->>Core: await FallingEdge(clk): its new state settles
    Env->>Env: check(): compare x1..x31, pc, all 64 memory words
    alt anything differs
        Env-->>Test: AssertionError naming what differed: test FAILS
    else all equal
        Env-->>Test: return, and the test can add its own asserts
    end
```

**Why the order matters:** the model runs first so its answer is ready. The core changes state on
the clock's rising edge; by the falling edge, half a cycle later, its new values are stable and
safe to read.

## 3.3 Loading a program (the driver)

```mermaid
flowchart TD
    A["await env.load(program, data, regs)"] --> B["start the 10 ns clock (first time only)"]
    B --> C["rst_n = 0: hold the core in reset"]
    C --> D["fill instruction memory with zeros (no-ops)"]
    D --> E["wait 2 rising edges: reset forces pc = 0"]
    E --> F["write the program, data memory and ALL 32 registers by the back door"]
    F --> G["rst_n = 1: release reset"]
    G --> H["create the reference model with the same program, memory and registers"]
```

**Two gotchas live here:**
- **Every register is written at load.** The register file has no reset, so on Icarus an unwritten
  register reads as `X` (unknown) and the test would crash reading it.
- **Values written by `load()` appear only after simulated time moves on.** Read a signal right
  after `load()` and you get the old value. Either run an instruction first, or
  `await Timer(1, "ns")`.

## 3.4 Inside the design

```mermaid
flowchart LR
    CLK[clk, rst_n] --> CORE
    subgraph TOP[rv32i_top]
        IM["rv32i_imem<br/>64 words<br/>index = (pc >> 2) mod 64"]
        CORE["rv32i_core<br/>decode, registers x0..x31,<br/>ALU, pc logic"]
        DM["rv32i_dmem<br/>64 words<br/>index = (addr >> 2) mod 64"]
        IM -- "instruction" --> CORE
        CORE -- "pc" --> IM
        CORE -- "address, write data, write enable" --> DM
        DM -- "read data" --> CORE
    end
```

Only `rv32i_core.sv` is the design under test; the harness mutates only that file. `rv32i_top.sv`
and the two memories are harness files the course provided. They never get mutated, which is why
the memory wrap-around rule has no bug in any pool.

Inside the core, one instruction goes: **fetch** (read the word at pc) → **decode** (opcode and
funct3/funct7 choose the operation) → **execute** (the ALU computes) → **write back** (register or
memory) → **next pc** (pc + 4, or a jump target), all in one clock cycle.

## 3.5 How `make` runs the tests

```mermaid
flowchart LR
    M["make -C capstone/riscv SIM=icarus"] --> MK["Makefile<br/>MODULE = test_smoke,test_final,<br/>test_yours,test_claude"]
    MK --> CC["cocotb makefiles"]
    CC --> IV["Icarus compiles the 4 .sv files"]
    IV --> PY["cocotb imports each test module<br/>and runs every @cocotb.test in order"]
    PY --> R["results.xml + the PASS/FAIL table<br/>+ coverage.yml + curve.csv"]
```

## 3.6 How the mutation harness scores us

```mermaid
flowchart TD
    H["python -m craft_mutate.mutate --pool X.yaml"] --> B["run the suite on the CLEAN core"]
    B -->|any test fails| X["stop: the testbench is broken"]
    B -->|all pass| L["for each mutant in the pool"]
    L --> C["copy rv32i_core.sv and apply find -> replace"]
    C --> S["run the whole suite on the mutated copy"]
    S -->|some test fails| F["FOUND"]
    S -->|all pass| V["SURVIVED"]
    F --> L
    V --> L
    L --> T["print found / total"]
```

Gradescope does the same with its 20 hidden mutants, using its own trusted copy of the design.
(Side effect: the harness overwrites `coverage.yml` with a mutant's numbers, so run a clean `make`
last before zipping or committing.)

## 3.7 Which file uses which

```mermaid
flowchart BT
    rv32i_model["lib/models/rv32i_model.py"]
    core_env["env/core_env.py"] --> rv32i_model
    stimulus["env/stimulus.py"] --> rv32i_model
    stimulus --> core_env
    coverage["env/coverage.py"] --> core_env
    test_final["test_final.py"] --> core_env
    test_final --> stimulus
    test_final --> coverage
    test_yours["test_yours.py"] --> core_env
    test_yours --> coverage
    test_claude["test_claude.py"] --> core_env
    test_claude --> coverage
    probe["probe.py"] --> stimulus
    probe --> coverage
    test_smoke["test_smoke.py"] --> rv32i_model
```

`test_smoke.py` is the course's original test and doesn't use `env/` at all.
