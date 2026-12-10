# Reproducibility guide

Everything below is for Windows. You never need to open the source code.

## 1. Requirements
| Item | Needed |
|---|---|
| Operating system | Windows 10 or 11 |
| Python | 3.10 or newer, added to PATH (`py -3 --version` or `python --version` must work) |
| Internet | Yes (package install and LLM calls) |
| API key | A DeepSeek key (https://platform.deepseek.com). Another OpenAI-compatible provider also works by editing `LLM_BASE_URL` and `LLM_MODEL` in `.env` |
| Disk | About 500 MB (virtual environment) |

Python packages (installed by `setup.bat` from `requirements.txt`): `openai`, `pandas`, `scipy`, `matplotlib`.

## 2. Set up
1. Extract the ZIP to a normal folder (for example `C:\ElicitAI`).
2. Double-click `setup.bat`. It creates `.venv`, installs the packages, creates the folders and copies `.env.example` to `.env`.
3. Open `.env` in Notepad. After `LLM_API_KEY=` paste your key. Leave the other two lines as they are:
   ```
   LLM_API_KEY=your-key-here
   LLM_BASE_URL=https://api.deepseek.com
   LLM_MODEL=deepseek-v4-pro
   ```
   Save the file. (`.env` is never part of the submission; `.env.example` has no key.)

## 3. Run everything: `run_all.bat`
Double-click `run_all.bat`. It runs five stages in order, stops at the first failure and says which stage failed:

| Stage | What happens | Where the result is |
|---|---|---|
| 1 | Checks the environment, `.env` and the LLM connection | console |
| 2 | `run.bat`: one full sample session. Input `examples\input\sample_idea.txt`, client answers come from `examples\input\sample_fact_sheet.txt` | `runs\<time stamp>\` |
| 3 | Copies that run into the example folders | `examples\prompts`, `llm_responses`, `intermediate`, `logs`, `output` |
| 4 | `run_experiment_demo.bat`: 2 apps x 4 conditions x 1 trial = 8 runs, then judged and summarised | `results\demo\` and `results\demo_judged\` |
| 5 | `run_analysis.bat`: statistics, tables and figures from the stored full experiment | `results\processed\analysis\` |

Approximate time and cost of `run_all.bat`: about 6 minutes and under 15 US cents in API fees (an estimate from our demo and sample runs; the time depends on the speed of the DeepSeek API; the sample run is
about 10 to 20 LLM calls; the demo is 8 runs). Stage 5 uses stored results and makes no API calls.

## 4. Run the pieces separately
| Goal | Command | Notes |
|---|---|---|
| One sample session | `run.bat` | optional own idea: `run.bat --idea "build me a pet shelter app"` then you answer the questions in the console |
| Demo experiment | `run_experiment_demo.bat` | about 5 minutes, a few cents |
| Full experiment (120 runs) | `run_experiment.bat` | about 1 hour of run time (our full run took 60 minutes for the 120 runs), about 1.4 million input and 0.07 million output tokens, under 1 US dollar in API fees. The DeepSeek dashboard shows 1.03 US dollars for the whole project up to 28 November 2026, which covers the experiment, both judging passes, the pilot and demonstration runs and the real-user sessions. Can be stopped and started again; finished runs are skipped. `--retry-failed` repeats failed runs. Prompts must match the frozen fingerprint |
| Judge the full experiment | `run_judge.bat` | LLM judge, 840 judgments |
| Statistics and figures | `run_analysis.bat` | exact paired signed-rank tests, tables, figures |
| Unit tests | `run_tests.bat` | 61 tests, no API calls |
| Connection test | `".venv\Scripts\python.exe" -m elicitai.cli --check` (after `set PYTHONPATH=src`) | one tiny call |

Stored full-experiment results ship in `results\raw` (every run: document, session record, trace) and `results\processed`
(`judgments.csv`, per-run metrics, `analysis\` tables and figures). To re-create them from nothing: `run_experiment.bat`,
then `run_judge.bat`, then `run_analysis.bat`.

## 5. What the sample run produces and how to read it
The path of one run, with the file that shows each step (all in `examples\`, copied from the sample run named in
`examples\SOURCE_RUN.txt`):

| Step | File type | Folder |
|---|---|---|
| Idea and fact sheet enter | `sample_idea.txt`, `sample_fact_sheet.txt` | `input\` |
| Prompt sent to the LLM | `tNN_interpreter_prompt_aK.txt`, `tNN_question_prompt.txt`, `final_generator_prompt_aK.txt` | `prompts\` |
| Raw LLM reply, before any processing | `..._response_...txt` | `llm_responses\` |
| Validated update handed to the matrix; stopping decision; chosen slot; question | `..._interpreter_to_matrix.json`, `..._stopping_decision.json`, `..._selector_to_generator.json`, `..._generator_to_user.json` | `intermediate\` |
| Time-stamped log of the whole run | `run.log` | `logs\` |
| Final results | `vision_document.md`, `vision_document_rup.md`, `requirements_status.md`, `session.json` | `output\` |

`tNN` is the turn number (t00 is the turn that reads the first idea); `aK` is the attempt number (a2 means a retry).

### The plain-named files (one step to start with)
`examples\README.md` lists them. They follow the first idea through the system:

| Step | File |
|---|---|
| Input | `examples\input\sample_input.txt` (the idea "Build me an app like Uber Eats."; the simulated client answers from `sample_fact_sheet.txt`) |
| Prompt | `examples\prompts\sample_prompt.txt` (Answer Interpreter, turn 0) |
| Raw LLM reply | `examples\llm_responses\sample_llm_response.txt` |
| Hand-offs between components | `examples\intermediate\module_A_to_B.json` (Interpreter to Matrix), `module_B_to_C.json` (Stopping Condition Checker), `module_C_to_D.json` (Slot Selector to Question Generator), `module_D_to_user.json` (first question) |
| Log | `examples\logs\sample_run.log` |
| Output | `examples\output\sample_output.md` (the Vision Document of the whole run) |

**Which input and prompts produced `examples\output`:** the input above, run with `run.bat` (condition D, the checklist
rule), which made 22 prompts (one Answer Interpreter prompt per turn, one question prompt per question, and the final
document prompt). Each is in `examples\prompts`, with its raw reply in `examples\llm_responses`. The final document was
written from the matrix after the last turn (`final_generator_prompt_a1.txt`). The same files exist for every turn
under their trace names, and `run_all.bat` stage 3 re-creates all of them, including the plain names, from the newest run.

## 6. Randomness
LLM replies are not exactly repeatable (the provider offers no seed). Temperatures are 0 for the answer interpreter, judge
and confidence check, and 0.3 for question writing, document writing and the direct baseline. Because of this the experiment
uses 3 trials per app per condition. Re-running gives close, not identical, numbers; the conclusions in the report are about
the pattern, not the third decimal. The run order and the prompts are fixed by `experiments\freeze_prompts.py` and the
rotation in `experiments\run_experiment.py`.

## 7. Troubleshooting
| Message | Fix |
|---|---|
| "Python 3 was not found" | Install Python 3.10+ and tick "Add python.exe to PATH", then run `setup.bat` again |
| "the file .env was not found" | Run `setup.bat` |
| "no API key found" / "CONNECTION FAILED" | Check `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` in `.env` (no quotes, no spaces) |
| Failure in the middle of the demo | Run `run_experiment_demo.bat` again; finished runs are kept |
| `pip` error in setup | Check the internet connection and run `setup.bat` again |
