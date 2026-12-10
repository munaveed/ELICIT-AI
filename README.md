# ElicitAI: an adaptive requirements-elicitation assistant

**Course:** COSC-4426-F01, Using LLMs in Software Engineering (Algoma University), Deliverable 3
**Group members:** Yahya Fazal (#5145161), Muhammad Ibrahim Naveed (#5147647)
**Group number:** not yet assigned by the course

## What the system does
A client starts with a vague one-line app idea ("build me an app like Uber Eats"). ElicitAI keeps a table of ten
requirement topics ("slots"), asks the client one targeted question at a time, and updates the table from every answer.
It chooses the next question from what is still missing, stops when the important topics are settled (or after 12
questions), and then writes a System Vision Document that clearly separates **Confirmed**, **Explicitly Excluded** and
**Unresolved** requirements. The LLM understands answers and writes text. Ordinary code decides what to ask, when to stop
and whether an LLM reply is acceptable. The experiment compares this design with three simpler baselines (Section 6).

## Steps to run (Windows)
1. Extract the ZIP into a new folder.
2. Double-click `setup.bat`. It creates the Python environment and installs the packages.
3. Open the new file `.env` in Notepad, paste a DeepSeek API key after `LLM_API_KEY=`, and save.
4. Double-click `run_all.bat`. It takes about 5 to 6 minutes and costs under 15 US cents. It ends with "ALL STEPS FINISHED".

`run_all.bat` runs five stages: (1) setup and connection check, (2) one sample session, (3) the plain-named example files, (4) an 8-run demo experiment with judging, (5) the statistics of the stored 120-run experiment.

Other scripts, run on their own:

| Script | Time | API key needed? | What it does |
|---|---|---|---|
| `run_tests.bat` | under 15 seconds | no | the 61 unit tests: matrix rules, stopping rule, slot selector, conditions A to D, statistics, packaging |
| `run_analysis.bat` | about 1 minute | no | recomputes the statistics, tables and figures of the 120-run experiment from the stored results |
| `run.bat` | a few minutes | yes | an interactive session with your own app idea |
| `run_experiment.bat` | about 1 hour | yes | the full 120-run experiment (optional; finished runs are skipped when it is restarted) |

## What `run_all.bat` produces
| Stage | What happens | Where the result is |
|---|---|---|
| 1 | Checks Python, `.env` and the LLM connection | on screen only |
| 2 | One full sample session (the "Uber Eats" idea, answered by a simulated client) | `runs\<time stamp>\`: `vision_document.md`, `vision_document_rup.md`, `requirements_status.md`, `session.json`, `run.log`, and `trace\` (every prompt and raw reply) |
| 3 | Copies that run into the example folders | `examples\prompts`, `llm_responses`, `intermediate`, `logs`, `output`, and the plain-named files (see `examples\README.md`) |
| 4 | Demo experiment: 2 apps x 4 conditions x 1 trial = 8 runs, then judged and summarised | `results\demo\` and `results\demo_judged\` (a small live demo; its numbers are not the 120-run results) |
| 5 | Statistics, tables and figures from the stored 120-run experiment (no API calls) | `results\processed\analysis\`: `analysis_report.md`, `tests.csv`, `descriptives.csv`, `per_run_metrics.csv`, figures |

Only stages 1, 2 and 4 call the LLM API. The main results to open are the three documents from stage 2 and `analysis_report.md` from stage 5.

## Without Windows or an API key
The `.bat` files are Windows scripts and the live runs need a DeepSeek key and internet access. Without them, the code tests and the statistics can still be run from the project folder with Python 3.10 or newer (the scripts above only wrap these commands):

```
PYTHONPATH=src python -m unittest discover -s tests
PYTHONPATH=src python experiments/analyze.py
```

On Windows Command Prompt, use `set PYTHONPATH=src` first. The first command runs the 61 unit tests (they use fake LLM replies, so no key is needed). The second recomputes the statistics of the 120-run experiment from `results\` and should print the four confirmatory results: T1 p=0.0020, T2 p=0.0781, T3 p=0.7500, T4 p=0.0039.

A live run is shown by stored files instead: `examples\` holds one complete sample session (input, exact prompt, raw LLM reply, each hand-off between components, log, final documents), and `results\raw\` holds all 120 experiment runs. The LLM is not deterministic and the provider has no seed setting, so a new live run can differ slightly from the stored results; every statistic is computed from the stored runs.

## Where to find each part
| Part | Where |
|---|---|
| Final report | `Final_Report.pdf` |
| Changes from Deliverable 2 and the reasons | `feedback/Feedback_Resolution_Table.pdf`, `changes_from_deliverable2.md` |
| Implementation (five components) | `src/elicitai/`; prompts in `prompts/` |
| Code tests | `tests/`, run with `run_tests.bat` |
| Setup, steps, timing and cost | this file and `REPRODUCIBILITY.md` |
| Sample input, prompts, raw LLM replies, hand-offs, log, output | `examples/` (start with `examples/README.md`) |
| Experiment code, test apps, answer keys, fact sheets | `experiments/` |
| Experiment results (all 120 runs, judgments, statistics, figures) | `results/raw`, `results/processed` |
| Real-user sessions | described in the report (Section 9.1) |

Full instructions are in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## 1. Summary table
| Item | Value |
|---|---|
| Language | Python 3.10 or newer |
| Main libraries | `openai` (API client), `pandas`, `scipy`, `matplotlib` |
| LLM provider / model | DeepSeek, `deepseek-v4-pro` through the OpenAI-compatible API (`https://api.deepseek.com`), thinking mode off |
| Source code | `src/elicitai/` |
| Prompts | `prompts/` (plain text, loaded at run time) |
| Configuration | `config/` and `.env` |
| Sample input / fact sheet | `examples/input/` |
| Sample internals (prompts, raw LLM replies, intermediate data, log, output) | `examples/prompts`, `llm_responses`, `intermediate`, `logs`, `output` (start with `examples/README.md`: plain-named files `sample_prompt.txt`, `sample_llm_response.txt`, `module_A_to_B.json`, `sample_run.log`, `sample_output.md`) |
| Experiment code and test apps | `experiments/` |
| Experiment results | `results/raw` (every run), `results/processed` (judgments, metrics, statistics, figures) |
| Unit tests | `tests/` (`run_tests.bat`) |
| Feedback table | `feedback/Feedback_Resolution_Table.pdf` |
| Final report | `Final_Report.pdf` |

## 2. System requirements
Windows 10 or 11, Python 3.10+ on PATH (tick "Add python.exe to PATH" when installing), internet access, and a DeepSeek
API key. No GPU. All scripts are Windows `.bat` files.

## 3. Architecture and components
Five components share one Requirements Matrix (the ten slots with a status each).

| Component | Kind | Responsibility | Input | Output |
|---|---|---|---|---|
| Answer Interpreter | LLM + code check | Reads the latest client text and proposes slot updates as JSON. Code validates the JSON (known slot, allowed status, text actually supported by the answer), retries up to 2 times, then keeps the matrix unchanged | latest client text, current matrix | validated update to the matrix |
| Stopping Condition Checker | code | Stops when all Critical slots are DEFINED and at least 80% of the 7 scored slots are resolved, or after 12 questions | matrix, question count | continue / stop + reason |
| Slot Selector | code | Picks the next slot: Critical before Important, UNCLEAR before MISSING, at most 2 asks per slot | matrix | slot name |
| Question Generator | LLM | Writes one plain question for that slot from the matrix and the conversation | slot, matrix, history | one question |
| Document Generator | LLM + code | Writes prose for each section; code checks the required sections exist, builds the final document and retries once before a plain fallback | matrix, history | System Vision Document |

**Slots and tiers.** Critical: target persona, core functionality, primary constraints. Important: data sources, platform,
security rules, integration needs. Nice-to-have: theming preferences, secondary edge cases, future features.
**Statuses:** MISSING, UNCLEAR, DEFINED, EXCLUDED. A slot is *resolved* when DEFINED or EXCLUDED (an EXCLUDED Critical slot
must still be DEFINED before stopping).

**How the components talk.** `engine.py` runs the loop: Interpreter -> matrix -> Stopping Checker -> Slot Selector ->
Question Generator -> client -> Interpreter ... -> Document Generator. Each hand-off is saved as a file in the run's
`trace/` folder (see `examples/intermediate`).

## 4. LLM use
Four kinds of call: interpreting answers (JSON mode, temperature 0, max 600 tokens), writing questions (temperature 0.3,
120 tokens), writing the document (temperature 0.3, 900 tokens per call), and, in the experiment only, a simulated client,
an LLM judge, and the confidence check of Condition C. Prompts live in `prompts/` (and `experiments/judge_prompt.txt`).
The prompts used in the experiment are fingerprinted (`experiments/freeze_prompts.py`) so a run cannot silently use
changed prompts.

## 5. Inputs, outputs and configuration
* **Input:** an app idea (text), plus answers typed by a person or given by a simulated client from a fact sheet.
* **Output per run** (`runs/<run id>/`): `vision_document.md`, `vision_document_rup.md` (same content in an IBM-RUP-style layout),
  `requirements_status.md`, `session.json` (all measured values), `run.log`, and `trace/` (every prompt, raw reply and hand-off).
* **Configuration:** `.env` (key, base URL, model); `config/model_config.json` (temperatures, token limits, timeout);
  `config/run_config.json` (threshold 0.8, 12 questions, 2 asks per slot, 2 retries, 3 failures abort);
  `config/fixed_questions.json` (the seven fixed questions of Condition B).

## 6. The experiment in one paragraph
Four conditions are compared on the same apps: **A** one-shot direct generation, **B** seven fixed questions,
**C** adaptive questions with an LLM confidence stop, **D** (ElicitAI) adaptive questions with the checklist stop.
There are 10 test apps and 3 trials each, so 120 runs, with the run order rotated. Each app has a private answer key
(5 required, 1 undecided, 1 excluded topic). A simulated client answers only from the app's fact sheet. An LLM judge places
each key topic in the final document; a hand check of a sample measures how far the judge and the question labels can be
trusted. Statistics are exact paired signed-rank tests. The result and all caveats are in `Final_Report.pdf`.

## 7. Validation and exceptional cases
Invalid or empty LLM JSON is retried and then ignored for that turn; non-answers do not overwrite notes; three failed API
calls in a row abort the run cleanly; a document missing required sections is regenerated once, then replaced by a plain
fallback built directly from the matrix; empty client input is re-requested; the experiment resumes after interruption.

## 8. Known restrictions and assumptions
English only; single client at a time; a cooperative simulated client is used for the main experiment; answer keys were
drafted with LLM help and reviewed by the authors; the LLM is not deterministic, so exact numbers differ slightly between
repeats; `deepseek-v4-pro` must still be offered by the provider. See the Limitations section of the report.
