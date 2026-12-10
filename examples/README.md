EXAMPLES: one complete run, step by step
=========================================
Run: see SOURCE_RUN.txt. Input: input/sample_idea.txt (the first idea) and input/sample_fact_sheet.txt (what the
simulated client knows and answers). Every file of the run is kept under its trace name (t01_..., t02_..., ...).
The files with the plain names below follow the first idea through the system (turn 0 reads the idea, then the first
question is chosen), so a reader can find the main steps at once:

  input/sample_input.txt                  the idea that enters the system ("Build me an app like Uber Eats.")
  prompts/sample_prompt.txt               the exact prompt sent to the LLM (Answer Interpreter, turn 0)
  llm_responses/sample_llm_response.txt   the raw LLM reply to that prompt, before any processing
  intermediate/module_A_to_B.json         Answer Interpreter -> Requirements Matrix: the update after the validator checked it
  intermediate/module_B_to_C.json         Stopping Condition Checker after turn 0: continue or stop, and why
  intermediate/module_C_to_D.json         Slot Selector -> Question Generator (turn 1): the chosen topic and what is already known
  intermediate/module_D_to_user.json      Question Generator -> client (turn 1): the first question that was asked
  logs/sample_run.log                     time-stamped log of the whole run (same file as logs/run.log)
  output/sample_output.md                 the final Vision Document (same file as output/vision_document.md)

Flow: input -> prompt -> raw LLM reply -> parsing and validation -> matrix update -> stopping check -> slot choice ->
next prompt (t01_...) -> ... -> final document prompt -> final reply -> output. Later turns (t01 ... tNN) and the final document
(final_generator_prompt_a1.txt / final_generator_response_a1.txt) have the same structure.
REPRODUCIBILITY.md, section 5, explains which input and which prompts produced the output.
