# 8. Running it: commands, Git and fixes

## 8.1 First-time setup on eustis

```bash
cd ~                                          # clone NEXT TO craft-vv-student, not inside it
git clone -b trackA-RISCV-v2 https://github.com/BrandonZabawa/final-project-track-A.git
cd final-project-track-A && git config pull.rebase false
git checkout -b <your-name>-tests             # your own branch
```
HTTPS needs a GitHub **personal access token** as the password (GitHub → Settings → Developer
settings → Personal access tokens → Fine-grained; give it **Contents: Read and write** on this repo).
If the VPN blocks SSH, use HTTPS.

## 8.2 Every session

```bash
source /opt/course/cocotb-env/bin/activate    # course tools (each new terminal)
cd ~/final-project-track-A && git pull         # get teammates' changes
cd code && export PYTHONPATH="$PWD/lib"        # each new terminal
```

| To... | Run (from `code/`) |
|---|---|
| run every test | `make -s -C capstone/riscv SIM=icarus` |
| run one test | `make -s -C capstone/riscv SIM=icarus TESTCASE=test_reset_pc` |
| try another random seed | `SEED=123 make -s -C capstone/riscv SIM=icarus` |
| score the released bugs | `python -m craft_mutate.mutate --tb capstone/riscv --sim icarus --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv` |
| score our bugs | the same with `mutants_mine.yaml` |
| probe the random stimulus | `cd capstone/riscv && python probe.py` |
| redraw the coverage chart | `cd capstone/riscv && python plot_curve.py` |
| lint | `cd capstone/riscv && verilator --lint-only -Wall --top-module rv32i_top lint_waivers.vlt rv32i_core.sv rv32i_top.sv rv32i_imem.sv rv32i_dmem.sv 2>&1 \| tee lint.log` |

**A good run ends with** `TESTS=12 PASS=12 FAIL=0 SKIP=0`.

End each session with:
```bash
cd ~/final-project-track-A && git add -A && git commit -m "what you did" && git push
```

## 8.3 Building the Gradescope zip

```bash
cd ~/final-project-track-A/code && make -s -C capstone/riscv SIM=icarus     # run LAST (clean coverage.yml)
cd capstone/riscv && rm -f ~/track-a-upload.zip && \
  zip -r ~/track-a-upload.zip . -x 'sim_build*' '*__pycache__*' 'results.xml' '*.vcd' '*.fst' 'REPORT.md'
```
Download the zip through VS Code and upload it to Gradescope as a **group** submission. The last
upload is the one graded.

## 8.4 Common errors and fixes

| You see | Cause | Fix |
|---|---|---|
| `No module named 'models'` | `PYTHONPATH` not set in this terminal | `export PYTHONPATH="$PWD/lib"` from `code/` |
| `ValueError ... Unresolvable bit ... 'x'` | reading a signal right after `load()`, or a register nobody wrote | run an instruction first, or `await Timer(1, "ns")`; always pass `regs=` |
| a test hangs forever | a `while` loop waiting on a signal without `await`ing | use `assert` instead, or `await` a trigger inside the loop |
| `NameError: SUB` (or similar) | helper not imported | add it to `from models.rv32i_model import ...` |
| `IndentationError ... <<<<<<< HEAD` | unresolved Git merge markers were committed | restore the file (`git checkout <good-commit> -- <file>`), or ask |
| `find-string not present` | a bug's `find` text doesn't match `rv32i_core.sv` exactly | copy the line straight from the `.sv` file |
| `coverage.yml` shows less than 84/84 | the mutation harness overwrote it | run a clean `make` again |
| weird old results after changes | stale build | `rm -rf capstone/riscv/sim_build` |
| `Your branch is ahead ... by N commits` | committed but not pushed | `git push` |
| `divergent branches` on pull | both you and GitHub have new commits | `git config pull.rebase false` once, then `git pull` |
| `CONFLICT` on pull | the same lines changed in two places | **don't** `git add -A` yet; run `git status`, keep one version per file (`git checkout --theirs <file>` keeps GitHub's), and check no `<<<<<<<` remains: `grep -rn "^<<<<<<<" code/` |
| "local changes would be overwritten" | unsaved edits | copy the file somewhere safe, `git checkout -- <file>`, then retry |
