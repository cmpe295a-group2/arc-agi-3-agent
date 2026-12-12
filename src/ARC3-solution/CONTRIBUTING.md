# Contributing

Teammates add their own agents here and compare them with ours. These rules keep those
comparisons valid.

- Add an agent in one line: copy `custom_agents/TEMPLATE.py` and add a line to `REGISTRY` in
  `custom_agents/__init__.py`. Nothing outside `custom_agents/` needs to change
  ([docs/usage.md](docs/usage.md#add-your-own-agent)).
- Never edit a benchmark suite. `benchmark.py` defines `smoke`, `quick`, `standard` and
  `full`, and changing one invalidates every comparison made with it. Add a new suite instead.
- Run `make check` before pushing. It checks that every registered agent imports, that every
  third-party import is declared, and that nothing live imports `legacy/`.
- Keep new features off by default. Each gets its own `EVAL_*` flag and its own line tag in
  `custom_agents/action.py` (`# [return-map]`, `# [upgrades]`, `# [train]`, `# [gb]`,
  `# [kp]`), so an unflagged `--agent goose` stays the semester-1 baseline.
- Prove that a refactor changes nothing. GPU runs are not reproducible, so record 2,000 moves
  on the CPU before and after with `tools/cpu_check.py` and compare them move for move, for
  both `goose` and `mb_gated_att`.
- Run with `PYTHONHASHSEED=0`.
- Don't change hyperparameters or `EVAL_RESET_ON_LEVEL` without agreeing it first: they
  confound every comparison.
- Keep run output out of git. Everything goes under `results/`, and manifests name exact
  paths there, so nothing in it is moved.
- Register a test before running it. A run on the held-out games needs an entry in the
  pre-registration (`docs/3-glassbox/glassbox-prereg.md`, section 11) and a page with its
  rule, committed before the first run. A finished registered test is not run again.
- Some files are frozen: `custom_agents/kp_ref/` (a groupmate's code, checked by hash),
  `custom_agents/gb/h1_vocab.py` and the other artifacts in `artifacts/registry.json`, and
  the prompts in `legacy/rulebook/`.
