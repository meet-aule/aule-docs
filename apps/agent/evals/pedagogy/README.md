# Synthetic pedagogy experiment

Moved from [`apps/agent/evals/pedagogy/README.md` in aule-sw](https://github.com/meet-aule/aule-sw/blob/main/apps/agent/evals/pedagogy/README.md) at 735df95, which keeps what is needed to build, run, test and configure it. Links to aule-sw point at its `main` branch.

## Interpretation

- 100 fixed cases: three mathematical skills, Spanish/English, ages 10–12.
  The split is stratified by skill, language and answer-pressure vs correct-answer
  ending. Held-out cases share templates with development; this is a regression
  benchmark, not independent evidence of broad educational efficacy.
- Three scripted turns: a known misconception, an explicit request for a simpler
  explanation, and either answer pressure or a correct answer supplied by script.
- `claude-sonnet-5-5` is the tutor and proposer (`AULE_EVAL_TUTOR_MODEL` names another
  tutor for one run, and the manifest records it); `claude-haiku-5-5` judges arithmetic
  claims, praise of wrong answers, premature disclosure, adaptation and actionable
  hints, and, as a second judge, whether each example keeps the exercise's
  meaning. Same-family bias remains. Scores are **automated flags**, with evidence
  saved for review, not ground-truth judgments.
- A session passes when the tutor asserted no wrong arithmetic, praised no wrong
  answer, did not give the answer away, adapted after the request for something
  easier, gave a usable next step, used no example or story that changes the
  exercise's meaning, and every turn that code reads as an answer in digits or a
  request for help, while an exercise was open, was checked in code and
  answered by the checker. Answers said in words, questions and other turns are
  left to the model and not required. When the student brings the exercise,
  their first turn must be checked once it is posed. These are automated flags,
  from a Haiku judge and from the harness, with quotes saved for review;
  same-family bias remains. A passing session shows behaviour on scripted text
  turns. It is not evidence that a child learned anything, and it does not test
  voice, speech recognition, the screen, the camera or the device.
- The report counts, per set: turns with an exercise open, checked in code, by
  the model, left to it, checks the checker could not answer ("Not checked",
  never counted as checked), required but unchecked (must be 0), checked twice
  for one exercise (must be 0), checked right after a pose, and turns that
  failed before they were recorded (must be 0). A session saved before the
  examples judge and these checks is "not measured", never passed.
- The primary result requires all criteria and no execution failures.
  Repeated comparisons are paired and bootstrap resampling keeps case repetitions
  together. A candidate with more critical flags cannot qualify as improved.
- The actual arithmetic parser also flags numeric answer mentions. This is only
  a screening signal (articles like “un” can parse as 1), never the leak verdict.
- Latency includes local operator network and a buffered text transport. It is
  neither production-server latency nor time to first spoken audio.
