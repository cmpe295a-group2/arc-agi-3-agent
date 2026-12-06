# ARC-AGI-3 Five Agents

Five agents for the 25 official public demo games. Requires Python 3.12+. [ARC Prize tasks](https://arcprize.org/tasks)

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
arc-five play random --game ar25 --cap 10000
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate` for setup.

Agents are `random`, `explore`, `hybrid`, `inkling`, and `bonsai`. Omit `--game` for all 25. Each `play` command uses one random seed for all games unless you pass `--seed`. The default budget is 10,000 actions per level. Results and action journals are saved under `runs/<timestamp>-seed-<seed>/<agent>/<game>/`.

## Local models

Save the GGUF in `models/`. Start its server, then use the matching agent with `arc-five play`.

- `inkling` uses Inkling 2 Mini UD-Q3_K_XL with Portfolio Review and object evidence. [GGUF](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/blob/main/Inkling-2-Mini-UD-Q3_K_XL.gguf) · [Unsloth server, b12631-mix](https://github.com/unslothai/llama.cpp/releases)
- `bonsai` uses Ternary Bonsai 2.5 27B Q2_0 with hypothesis tests. [GGUF](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/blob/main/Ternary-Bonsai-2.5-27B-Q2_0.gguf) · [llama.cpp server, b11556](https://github.com/ggml-org/llama.cpp/releases)

```console
llama-server --model models/Inkling-2-Mini-UD-Q3_K_XL.gguf --alias inkling-mini-ud-q3-k-xl --host 127.0.0.1 --port 8080 --ctx-size 6144 --parallel 1 --jinja
llama-server --model models/Ternary-Bonsai-2.5-27B-Q2_0.gguf --alias ternary-bonsai-2.5-27b-q2_0 --host 127.0.0.1 --port 8080 --ctx-size 6144 --parallel 1 --jinja
```

## Policy sources

- Hybrid state graph, object segmentation, and response-guided sampling. [BlindSquirrel](https://github.com/wd13ca/ARC-AGI-3-Agents/tree/641c00ef6b149527e5268927a664a6a6d6bb13fa) · [StochasticGoose](https://github.com/DriesSmit/ARC3-solution/tree/a6e77bbf90b5438d37f2d4d35b1c4825d769844d)
- Returning to visited states, extending inputs, and choosing among controllers. [Go-Explore](https://arxiv.org/abs/2004.12919) · [Temporally Extended Exploration](https://arxiv.org/abs/2006.01782) · [Agent57](https://arxiv.org/abs/2003.13350)
- Object changes and hypothesis tests against observations. [Tufa Labs Duck](https://github.com/Tufalabs/duck-harness/blob/main/ARC3-Inference/inference/agent/prompts.py) · [OPINE-World](https://arxiv.org/abs/2607.01531)
- Contingency probes and reversible effects. [Contingency Awareness](https://cdn.aaai.org/ojs/8321/8321-13-11849-1-2-20201228.pdf) · [Binary linear algebra](https://people.sc.fsu.edu/~jburkardt/classes/imps_2017/11_28/2690705.pdf)
- Intermediate-frame cues and context-retention research. [Kepler](https://arxiv.org/abs/2610.00834) · [OpenAI ARC-AGI-3 harness study](https://openai.com/index/how-two-settings-tripled-our-arc-agi-3-scores/)

See [third-party notices](THIRD_PARTY_LICENSES.txt).
