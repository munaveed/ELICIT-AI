# Changes from Deliverable 2

Every difference between what Deliverable 2 planned and what Deliverable 3 implements, with the reason. Rows marked * are promises that were not fully kept; they are also described in the Limitations section of the Final Report (Section 13). The same table is Appendix A of Final_Report.pdf.

| # | Deliverable 2 plan | Final implementation | Reason |
|---|---|---|---|
| 1 | Three statuses: DEFINED, UNCLEAR, MISSING | Fourth status EXCLUDED, set only when the client says a topic is not wanted in version 1 | Unsettled is not excluded (feedback) |
| 2 | "Out of Scope" section filled from every non-DEFINED slot | Two sections: Explicitly Excluded (only EXCLUDED slots) and Unresolved Requirements (UNCLEAR and MISSING). Code decides the placement | Main concern of the feedback; caused the extra deduction |
| 3 | Stop when all Critical and 80% of seven slots are DEFINED, or after 12 questions | Same rule, but DEFINED or EXCLUDED counts as resolved; Critical slots must still be DEFINED | An explicit exclusion is a client decision. Risk noted: a wrong EXCLUDED also counts |
| 4 | Validator: not empty, valid JSON, known slots, legal statuses | Also: a Critical slot can never be EXCLUDED, and an update to MISSING is ignored | Protects the matrix from two kinds of damage found while testing |
| 5 | Interpreter prompt of Deliverable 2 | Added EXCLUDED with examples; undecided is UNCLEAR; partial answers are UNCLEAR; a one-line idea does not define features; replies that add nothing change nothing; an exclusion must be about its own slot; abstract examples | Problems found in pilot and demonstration runs (Section \ref{sec:method}, Challenges) |
| 6 | Question prompt: one question under 25 words | Added: ask for the whole answer and keep one topic per question | Partial answers from "who is it mainly for" |
| 7 | Writer asked for sections under given headings | Headings copied exactly and checked by code; each section only uses its own note; retry tells the model why | Writer invented headings and a "developer" |
| 8 | Simulated client described in words | Client prompt written; gives details whenever the analyst returns to a topic | Client was too literal |
| 9 | Condition B: "seven pre-written questions" | The seven questions are written (`config/fixed_questions.json`), one per scored slot | Not listed in Deliverable 2; written after the pilot, not tuned on any test app |
| 10 | App 1 is "an app like Uber Eats" | App 1 is a pet-shelter adoption app; Uber Eats is only the sample for `run.bat` | Keeps sample and demos away from the test set |
| 11 | One pilot app outside the ten | Two demo-only apps (app11, app12) that never enter the results | Earlier demos had touched test apps |
| 12 | Key written first, fact sheet derived; every topic has a definite answer | Every topic is REQUIRED, UNDECIDED or EXCLUDED (5, 1, 1 per app; Critical always required) | The new measures need topics that must stay open or excluded |
| 13 | Keys written by another LLM and reviewed | Same; two keys corrected (app02, app08) | app02 contradiction caused a false exclusion |
| 14 | Completeness = correct topics / 7 | Correctly stated REQUIRED topics / 5; partial credit reported separately | Undecided and excluded topics are not to be stated |
| 15 | No measure of wrong exclusions | Added: wrong confirmations, incorrect exclusions, missed exclusions, undecided topics left open | Feedback |
| 16 | Judge marks each topic correct, wrong or missing | Judge gives placement (confirmed, excluded, unresolved, absent) and match (yes, partial, no) | The old three words cannot show an incorrect exclusion |
| 17 | Premature stop = Critical topic not matching the key at the stop | Judged on the final document written from the matrix at the stop. Strict version is primary; lenient version added later* | Most Critical topics are judged partial, so strict is very sensitive |
| 18 | One judge prompt | Judge v1 first, then v2 (two added rules); all 120 runs re-judged, both reported* | v1 misplaced exclusions and graded vague text as wrong |
| 19 | Wilcoxon tests, four confirmatory at 0.0125 | Same four tests, implemented as an exact signed-rank test valid with ties; others exploratory; added a 95% bootstrap interval and a rank-biserial effect size for every comparison, and standard deviations in the results | Ties are common with discrete scores; Deliverable 3 asks for intervals, effect sizes and spread |
| 20 | RQ3 labels: DEFINED or UNCLEAR | Four labels: DEFINED, UNCLEAR, EXCLUDED, NONE | New EXCLUDED status; answers with no information |
| 21 | Hand-check of a judge sample (size not stated) | 16 documents (112 of 840 judgments) and 120 client answers; blind, two members, differences settled, agreement, kappa and interval reported | Feedback asked for size and for how disagreements are handled |
| 22 | "We do not tune any prompt on the ten test apps" | Demonstration runs 1 and 2 used apps 02 and 05 and led to prompt changes; later demos use only app11 and app12* | Disclosed; demo results are excluded from the analysis |
| 23 | One System Vision Document | Main document plus two code-built views: an IBM-RUP-style layout and a ten-topic status sheet | Readable layout and audit view; no LLM, so results are unaffected |
| 24 | Prototype as one Python script, 7 tests | Package (`src/elicitai`), prompts and configuration in files, 61 offline tests, Windows scripts, `run_all.bat` | Deliverable 3 requires a structured, reproducible project |
| 25 | Session log with transcript and matrix | Also every prompt, raw reply and component hand-off saved per run; `examples/` holds a full sample | Deliverable 3 requires visible internal steps |
| 26 | Freeze prompts after the pilot | Fingerprint stored in every session; the runner refuses to start if it differs | Makes the freeze checkable |
| 27 | Real users not planned | A small real-user test with follow-up questions | Feedback suggested it |

**Unchanged:** five components plus matrix; slot order (Critical before Important, UNCLEAR before MISSING); two asks per slot; Nice-to-have slots never asked; limit of 12 questions; 80% threshold; two retries and three failures in a row abort a run; model `deepseek-v4-pro` with thinking off; temperatures 0 / 0.3 / 0.3; ten apps, four conditions, three trials (120 runs); conditions A to D.
