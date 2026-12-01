# Platform

Moved from [`apps/platform/README.md` in aule-sw](https://github.com/meet-aule/aule-sw/blob/main/apps/platform/README.md) at 735df95, which keeps what is needed to build, run, test and configure it. Links to aule-sw point at its `main` branch.

## People, as FHIR R4

The tables that hold people follow FHIR R4's resources, so an export can be
written without changing them. Nothing is served as FHIR yet.

| Table | FHIR R4 | How |
|---|---|---|
| `families` | `Group` (`type: person`, `actual: true`) | Its members are the family's children. Siblings are children of the same family; they are not stored as a relationship. `source`, the link it signed up from, is Aule's own |
| `children` | `Patient` | `nickname` is `name.text`, `birth_year` is `birthDate` (a year alone is a valid FHIR date), `language` is `communication.language` |
| `guardians` | `RelatedPerson`, one per child | `name`, and `email` as `telecom` with `system: email`; `patient` is the child |
| `guardian_children` | `RelatedPerson.relationship` | A code of `http://terminology.hl7.org/CodeSystem/v3-RoleCode`: `MTH`, `FTH`, `STPMTH`, `STPFTH`, `GRMTH`, `GRFTH`, `AUNT`, `UNCLE`, `SIB`, `GUARD` or `FAMMEMB`. No row: the guardian has not said. Who may see a child does not depend on it |
| `consent_records` | `Consent` | One per purpose and answer; `granted` is `provision.type` `permit` or `deny` |
| `devices` | `Device` | |

A teacher or a tutor outside the family would be a `Practitioner` with a
`PractitionerRole`; there is none yet. The tutor's memory keeps nothing about
the people in a child's life.

## The plan written ahead

The supervisor takes several seconds to write a session's plan, and the tutor does not wait for it: it greets with the student's profile and gets the plan with the answer to its first turns. So that the plan is there from the first word, it is written ahead.

For each selected skill proposed by the learner model, the stored brief records the recommendation reason and the latest checked attempt for that skill in the history used to plan, if one existed. A cached plan keeps this original reference when served. Earlier briefs have no reference. Internal attempt identifiers stay in the stored brief and are omitted from tutor prompts and the API response.

- **When:** the review of a session queues a second job, `plan_ahead`. It writes the plan for the child's next session, for what the family asked this time, and keeps it with the review (`session_reviews.next_brief`). One plan is kept for a child: the one that follows the latest review.
- **Which session takes it:** a kept plan answers one question and carries its key, a hash of the supervisor's instructions and of all it reads to plan: the student, the objective, the skills the learner model offers and the reason for each, the memories and the step the last review suggested. A session that would ask the same question takes the plan, within the first moments of its start, and the supervisor is not asked. The learner model's probabilities and the order they put the skills in are left out of the key: they move a little every day while the question stays.
- **Otherwise** the plan is written at the session's start, as it always was. That happens when the family asks for something else, when a review has become due or the learner model offers other skills, when the profile or the memories changed, when the plan has waited 7 days, and at a child's first session.
- **Consent:** a plan written with the child's memories is kept only if the guardian still agrees to them when it is stored. Taking that consent back, or deleting one memory, deletes the kept plan. None is written for a child without consent for voice.
- **Cost:** one plan more for each reviewed session, counted with that session; the session that takes it asks for none. Only the supervisor's plans are kept: without a supervisor nothing is.

## Checked exercises

The tutor does not decide whether an answer is right, and while an exercise is open it does not know the answer. It states the exercise as arithmetic; [`exercise.rs`](https://github.com/meet-aule/aule-sw/blob/main/apps/platform/src/exercise.rs) works it out with exact fractions and reads what the student said ("siete octavos", "7/8", "0,875", "uno y medio"). A wrong answer that matches a known mistake gets its name (adding tops and bottoms, keeping one denominator, the opposite operation, upside down).

[`practice.rs`](https://github.com/meet-aule/aule-sw/blob/main/apps/platform/src/practice.rs) holds the rules for what happens next, adapted from the rule engine of the earlier text demo:

1. **Find out first.** The first two exercises on a skill get no hints and no "right" or "wrong". Both right: the skill is known, move on.
2. **Teach, then practise.** Otherwise the tutor teaches with a worked example and asks the student to explain it back.
3. **Help that grows.** A wrong answer in practice gets a hint aimed at the mistake, a second one, then a worked example with other numbers. The exercise stays the same. The right amount in the wrong form costs no hint. "No sé" gets the next hint without counting as a wrong answer. Stating the open exercise again keeps its tries and hints.
4. **Stuck is allowed.** After that the exercise is worked out together (only then is the answer given to the tutor), the idea is taught again and practice starts over.
5. **Enough is enough.** Three exercises solved in a row, each from a different angle, and the skill is done for the session.

The learner model records each closed exercise on a curriculum skill. An unaided first-try solution earns full credit. A solution after a wrong answer, a recorded hint, or an observed disclosure of the answer earns half credit. Working it out together earns zero. Each new checked attempt identifies the exercise and evaluator revision and counts hints issued by the exercise system. In conversation, a tutor disclosure can leave the hint count at zero. The attempt links to the stored exercise, which separately records whether the student's first try was right. Grading uses disclosures already recorded when the answer is checked. A tutor turn received at the same time can be missed, and later turns do not change the grade.

The skills endpoint breaks down the attempts used by the model by their source. The session engine and the in-session exercise checker grade answers directly. Families can also report an answer and operators can import one. The supervisor's retrospective interpretation stays available for reviewing the session. It contributes no attempt, ability update or practice date to the learner model, and new reviews leave question and skill difficulty unchanged. Historical attempts retain their original difficulty snapshots and previously calibrated difficulty values can reflect earlier reviews. The exercise revision and hint count on older rows remain unknown.

What it does not check: anything that is not arithmetic on whole numbers, fractions and decimals (comparisons, word problems that are not reduced to an operation, geometry). The tutor carries on unchecked for those.

### A problem the student brings

Rule 1 is for the tutor's own questions. Asked as one of them, a problem from the student's homework got no verdict: a right answer was answered with «anotado» and one more question. Stated with `brought: true`, an exercise is the student's own:

- it is never a probe: a wrong answer gets the hints of rule 3, and a right one is told so, with `say` only "Correct. Say so.", since what follows is the next problem of their homework and not an exercise of the tutor's;
- it is on no skill's track: it does not count towards rules 1, 4 and 5 for the tutor's own exercises on that skill, before or after;
- it gives the learner model nothing, with a `skill_id` or without: who worked a homework problem out, and when, is not known. It is still an exercise tried and got right in the session's facts for the family, and one of the review's checked facts.

Stating the open exercise again keeps how it was first stated.

### What the review holds to

The review that writes the family's summary and the memories reads the conversation, and once repeated a tutor that was wrong: a right 1692 refused three times became «no logró terminar la suma» and a memory to match. It is now given what code established next to what was said, and one sentence that says those facts outrank the tutor's words about the same answer:

- `checked_exercises`: each exercise of the session that got an answer, `{exercise, right_answer, result, tries, hints, students_own_problem}`, from the exercise checker;
- `checked` on a child's turn: what the turn states that the agent verified. The agent sends it with the turn in `POST /v1/agent/session/turns`, as `verified`:

```json
{ "seq": 12, "role": "child", "content": "entonces es 1692",
  "verified": [{ "expression": "1440 + 252", "said": "1692", "right": true }] }
```

`expression` is the calculation as it is shown (digits, `+ − × ÷ : * /`, brackets, `%`; 120 characters at most), `said` the result the student gave for it as they wrote it (a whole number, a decimal or a fraction; 40 at most), `right` the agent's verdict. At most 8 to a turn, on a child's turn only, and no other field: anything else is a 400. The platform works each one out again and keeps only those its own arithmetic confirms; the others are left out and counted in the log, never quoted. They are stored with the turn (`session_turns.verified`) and go when it goes.

Not given to the review: the answers the session engine graded. In a session the engine runs, the family's summary is the engine's own report, and its verdicts are said in the engine's words.

## Sessions run by the session engine

The session engine in [`engine/`](https://github.com/meet-aule/aule-sw/blob/main/engine/README.md) decides a whole session without a model: a screening, then for each level a discovery stage and practice, then the homework or a simulated exam, and the report for the family. [`engine`](https://github.com/meet-aule/aule-sw/blob/main/apps/platform/src/engine/mod.rs) runs it for a session, and the tutor says what it decides.

The engine runs a session only when all of this holds; otherwise the session is created as always and `engine` is `false`:

- the request sent `engine: true`;
- the session has a child and its language is Spanish (the engine's texts exist in Spanish only);
- the objective is one the compiled-in bank covers. Today that is fractions in mathematics: `subject` is `matematica` or left out, and `topic` names fractions ("Fracciones", "suma de fracciones").

An operator's session may also send `engine_start`, for a test that must begin at the same place every time: `{"levels": {"Fracciones": 2}}` starts the engine as if that level had been reached, in place of what the child's sessions left. Only the bank's topic and its levels are taken, and a child's session that sends it is answered 400.

| The objective's `kind` | The engine's objective (`TipoObjetivo`) |
|---|---|
| `homework` | `Tarea`, with `due` as its date. The exercises are the bank's own homework, not the student's; with a [photo of the homework](#a-photo-of-the-homework), only those up to its level |
| `exam_prep` | `Preparacion`, with `due` as the date of the exam: the engine simulates it |
| `explore` | none: the engine's `Extracurricular`, with the topic as the family's suggestion |
| `exam_review` | not run by the engine: its `Correccion` needs the exam the student sat (the questions they missed, what they answered), which the platform does not have |

The child becomes the engine's profile (`Perfil`): the nickname is the student's name, the interests choose the setting of the exercises, and the family's first guardian is who the report greets. The day is the session's own, in the server's timezone setting.

### What the agent gets

The supervisor's plan is not the tutor's to follow in these sessions: the engine decides what is worked on and asks every question. Of the plan, `instructions` and the late `plan` carry only its "About this student" lines, or nothing when it has none. Given the whole plan, the tutor's model set the plan's activities against the engine's ("Mira la barra… cuenta todas las partes", the plan's first activity word for word, in the middle of the engine's explanation), and then judged the child's next answer against its own question. The plan is still written and kept whole, for the review and for the team.

A line is `{"say", "show", "reword", "echoes"}`:

- `say` is the engine's text, word for word.
- `show` is a visual of [`contracts/visuals`](https://github.com/meet-aule/aule-sw/blob/main/contracts/README.md), or `null`. Each drawing of the engine is translated to the closest kind (bars, circles, counters, a table for the activities of a break, the statement as an `exercise`); one with no faithful kind, such as a number line cut into fractions, is not approximated. A bar or a circle the engine draws without a label is sent with `labelled: false`, because a screen would otherwise write the fraction next to it, and that is often the answer.
- `reword` is true when the engine would have a model word the line; `say` is then its scripted fallback.
- `echoes` is true for lines that answer something the student said in their own words (text and conversation, as opposed to a graded answer, a hint or a break). The engine does not repeat those words today, but the agent should not treat such a line as fixed text.
- `choices`, only on a line that asks something whose answers are known, is what the student can tap under it, as [`contracts/choices`](https://github.com/meet-aule/aule-sw/blob/main/contracts/README.md) has it: `{"options": ["Sí"], "multiple": false}`. They are the engine's own words: its questions' (`Motor::opciones`: «Sí» to «¿Empezamos?», a break's four activities, «No tengo mi tarea» while it waits for the homework's photo, «Sí, fracciones» and «Sí» or «No» when it proposes the topic), and an exercise's options, under the last line of each turn the engine says while that exercise waits for one of them (its statement, a hint after a wrong one), but not while an answer is held for how it was worked out. Only the last line of a turn has them. A tapped option comes back as `said`, as if the student had said it.

The platform adds lines the engine only puts on a page: the statement of each new exercise (with its drawing), and the statement and steps of a worked example.

`GET /v1/agent/session` returns `"script": {"lines": [...], "closed": false}` with the opening. Asked again before anything was said it returns the same opening; later, a line with what is on the screen.

`POST /v1/agent/session/said` takes `{"said": "...", "explanation": "..."}` (`explanation` only when the caller can tell it apart; both up to 500 characters) and returns:

```json
{ "lines": [{ "say": "...", "show": null, "reword": false, "echoes": false }], "converse": null, "closed": false }
```

- `converse` is `null` when the lines are the whole turn. Otherwise it is the engine's rules for this moment, and the tutor's model answers in its own words after saying the lines: what is on the screen, and what it may not do (in the screening: no help, and never whether an answer is right). In a break the rules are the break's own and no other: none of them returns to an exercise, and the model is told never to name one or announce that work resumes.
- `closed` is true once the engine has finished the session; the lines are then its goodbye. The agent closes the session as always.
- An empty `said` means that only time has passed: the engine's clock is applied and any line that is due comes back (a hint for an exercise that is taking long, the end of a break, the warning before the last exercises), with `converse: null`. It is never an answer and it stores nothing when nothing was due. The agent may call it on a timer; a line due while nobody speaks is otherwise said with the next thing the student says.
- 409 when the session has ended or the engine does not run it. Reported before the opening was asked for, it returns the opening and does not read what was said.
- `awaits` is there only while the engine waits for something the agent has to act on, and says what: `"homework_photo"` (see [below](#a-photo-of-the-homework)). The same goes for every `script`. Without it, the answer is as above.
- `"right": true` is there only when the engine's own check found an answer of this turn right, in a stage that tells the student so: a guided step or the explanation of the discovery, the practice, the homework, the correction. The agent then sends the screen [`contracts/right-answer`](https://github.com/meet-aule/aule-sw/blob/main/contracts/README.md#right-answers), before it says the lines. It is the grade itself, read as it is handed to the engine (`Engine::apply`), not a line's wording: a right amount whose explanation is still missing, or in the wrong form, is not right yet. The screening and the simulated exam grade an answer and say nothing of it, so they never carry it. A `script` for an answer typed on the page carries it the same way.

`POST /v1/agent/session/turns` keeps working: turns are stored and reviewed. `pause` is always null: breaks are the engine's, at 30 and 60 minutes of a session long enough to have them and when the student says they are tired, and they arrive as lines. The supervisor does not read the session while it runs: the engine decides what the tutor does next, so its advice was never written, and two thirds of its reads were spent here. So `guidance` stays empty and `stop` stays null: a student who is plainly not working is no longer warned and the session is not closed for it. The review after the session still reads all of it. When an answer was typed on the page, the answer to the next report carries `"script": {"lines": [...], "closed": bool}`, once.

### How what the student says is read

Spoken words arrive as one text, and no model reads them:

1. "Estoy cansado" starts the engine's break, and asking to leave the screening leaves it.
2. When an answer is awaited and the text holds one, it is graded with the engine's own checker (value and form). Where the exercise has options, the text holds an answer when it names one of them: by its words ("falso", "mayor"), or, for an option written in digits such as "5/6", said as a fraction ("cinco sextos"). The answer is the number said before "porque" or the end of the first sentence, when there is one there; the whole text is the explanation, checked with the engine's key words. Where an explanation is required and missing, the answer is held and the student is asked once how they worked it out. «Un» and «una» before another word are articles, not the number one: «¿me das una pista?» holds no answer and is a request for a hint.
3. "No sé" is a wrong answer where there are no hints (the screening, the simulated exam) and a request for a hint elsewhere. "No entiendo" in the screening is a question, not an answer.
4. In the guided moments (a date, "¿empezamos?", the theory) text that moves the session on goes to the engine as text. At «¿Seguimos?» that is a word of agreement, alone or at the start of a longer answer («Ya, entendí. Los pedazos siguen siendo quintos.»), unless what follows asks, objects or wants it said again.
5. Anything else is conversation: the engine is told its intent, from its own deterministic classifier, and `converse` is returned. Asking for help or for the answer gets the engine's hints, or its fixed line where there are none; asking to hear the exercise again gets its statement.
6. What sounds like an answer and cannot be taken as one gets the tutor's own fixed line, «No te entendí, ¿me repites tu respuesta?», and is kept as conversation; the model is not asked. That is a short text with a number that cannot be read as an answer at this step (a number where one of the options is asked for), and, once for an exercise, a wrong number that the hearing writes for the right one: «doce» where «dos» is expected or the other way round, and «trece» and «tres». Said again, it is graded as it is heard. A number said in the plural («Cincos») is read as the number.
7. In a break nothing is an answer: there is no exercise on the screen. The break ends when its time is over and something is said, since nobody ticks the engine while nobody speaks, and what is said then is not read: it belongs to the break. The exception is the right answer to the exercise a break the student asked for had stopped, which they had already heard: said then in at most six words that are not a question, it is graded as any answer is. A wrong number is not taken, as «hice diez saltos» is talk about the break; the exercise is said again and they answer it. A break the engine gives between two exercises stops none.
8. Conversation does not bring the answer the engine waits for, and by voice a misheard number is conversation too. The third time running at a step that waits for an answer or an explanation, the engine says its question again, as the whole turn (`converse` is `null`); an answer, a hint asked for or any other step starts the count again. In the theory it moves on by itself instead.

An answer typed on the page is only ever an answer: rules 1 and 5 do not apply to it.

### The page

`GET /v1/sessions/{id}/step`, for the operator or a guardian of the child:

```json
{
  "stage": "Tamizaje",
  "progress": "Pregunta 1 de 5",
  "route": [{ "name": "Tamizaje", "detail": "5 preguntas", "state": "current" }],
  "card": {
    "mode": "tamizaje", "title": "...", "statement": "...", "visual": null, "options": [],
    "asks_answer": true, "asks_explanation": true, "is_exercise": true,
    "note": "...", "hints_allowed": false, "format_help": "..."
  },
  "elapsed_seconds": 95,
  "closed": false
}
```

`state` is `done`, `current` or `pending`; `card` is `null` between exercises. The step never carries the expected answer, the key words of an explanation or its criteria: it is built field by field from what the engine shows a student. While the engine waits for a photo of the homework the step also has `"awaits": "homework_photo"`, so the page can point at the camera. While it waits for the answer to one of its own questions, the step has what its line offered to tap, `"choices": {"options": [...], "multiple": false}`; an exercise's options stay on its card.

### A photo of the homework

Off unless the setting `AULE_ENGINE_HOMEWORK` is 1 and the agent says it can read a photo when it starts the session: `GET /v1/agent/session?homework=1`. Nothing, or 0, is no photo; 2 is for also working through the homework itself, which the engine does not do yet, so today it counts as 1. The session gets the lesser of what the agent says and the setting, fixed when the engine starts: a tutor that reconnects does not change it.

In a homework session the engine then asks to see the homework at the camera once it knows the student's level: after the screening, which closes without the plan, or at the start when the level is already known. While it waits, `awaits` is `"homework_photo"`, and everything the student says goes to the engine, which answers it itself: «no tengo» goes on without the photo, anything else is reminded of the camera, and the third turn without a photo goes on without it. A tutor that reconnects is given that reminder as its script.

`POST /v1/agent/session/homework` takes what the agent read, and returns what `said` returns:

```json
{ "outcome": "read", "level": 3, "confidence": 0.82 }
```

- `outcome` is `read`, `other_subject`, `no_homework`, `unreadable`, `unavailable` or `shown`. `level` (1 to 5, the highest in sight) and `confidence` (0 to 1) go with `read`, and only with it.
- Any other field is a 400, so the photo itself never reaches the platform. What is stored, as an input of the engine, is the outcome, the level and the confidence in percent.
- A photo that cannot be read, read with a confidence under 70%, or without a homework in it is asked for again; at the second one the session goes on without it, with the bank's homework as before. So does a homework that is not fractions, which the student and the family are told.
- A level is the homework's target: the plan is told and reported then, and the bank's homework keeps only its exercises at that level or below. When none is left, the engine says the homework is ready to do and the objective is complete.
- 409 when the session has ended, the engine does not run it, or it does not wait for a photo; `shown` is a 409 for now, since no session works through the homework yet.

To turn it off, set `AULE_ENGINE_HOMEWORK=0`. To go back to an image from before it, set 0 and wait for the open sessions to end first: an older image cannot rebuild a session that stored a `homework` input.

### What is stored, and for how long

The engine keeps its state in memory and cannot be serialized, so a session is stored as the inputs that went into it (`session_engine_inputs`), in order, each with the engine's clock when it was applied. Applying them again rebuilds the same engine: after a restart, in the worker, or in another process. The engine's clock is set by the platform from the time since the session's first input; before each input the time that passed is applied, so a hint for an exercise that takes long, the end of a break and the warning before the last exercises happen on time.

The inputs hold what the student said, so they follow the rule of the transcript: deleted after the review unless the guardian agreed to keep transcripts, then when a kept transcript expires, and when that consent is taken back. They are never logged.

### The session's own numbers

In a session the engine runs, three numbers on the session's row are the platform's to keep, as things happen, because the agent does not see them:

- `breaks` is the engine's count of the breaks it gave, asked for or its own. The agent counts breaks only in a session its model leads.
- `child_turns` and `child_chars` count everything the student sent to the engine: said aloud, written in the chat, tapped, or typed in the answer box of the page. The agent's report of turns has only the turns its model answered, and never an answer typed on the page; the session's end leaves these two as counted and takes the tutor's from the report, as before.
- For the family's home, a screening's questions are `screening`, not exercises: they find a level, and nobody is told which were right.

### One session length

The engine's session is as long as the platform's (`AULE_SESSION_MINUTES`), inside the engine's own rule of 30 minutes to an hour and a half: 20 becomes 30, 120 becomes 90. The length is fixed when the session is created. The engine closes at that time, warns a few exercises before, and does not start a level it cannot finish, so a short session ends early. With the default of 20 minutes the room closes before the engine's 30: an engine session wants `AULE_SESSION_MINUTES` of 30 or more.

### What is kept between sessions, and what the learner model gets

When a session the engine ran is reviewed, three things are written from its stored inputs:

- **The child's engine profile** (`children.engine_profile`): the level reached in each topic, a screening left half way, the minutes each level took and the ids of the exercises already used. Levels and ids only: no name, and nothing the student said (a topic they asked for stays out). The next engine session of that child starts from it, as it was when the session was created. The engine then follows its own rules: a topic with a known level is not screened again, and a screening left half way is taken up at the last level answered with another question. It is erased with the child.
- **An attempt per graded exercise** in the learner model, with source `engine`, the exercise's id as `question_id`, and credit 1 when solved at the first try without help, 0.5 after a wrong answer or a hint, 0 when the engine gave up on it. A screening or simulated-exam question is one answer: 1 or 0. The supervisor's review adds no reading of its own for those skills.
- The report, below.

Each exercise is recorded under a skill of `curriculum/math-primaria.json`. The engine's levels are wider than the catalog's skills, so the exercise's own arithmetic chooses within the level:

| Level | Exercise | Skill |
|---|---|---|
| 1 | any | `fracciones.concepto-numerador-y-denominador` |
| 2 | a comparison with `<`, `>`, `=` | `fracciones.comparar-distinto-denominador` |
| 2 | anything else | `fracciones.equivalentes-y-simplificar` |
| 3 | two fractions added / subtracted | `fracciones.sumar-igual-denominador` / `fracciones.restar-igual-denominador` |
| 3 | anything else | `fracciones.numeros-mixtos-e-impropias` |
| 4 | two fractions added / subtracted | `fracciones.sumar-distinto-denominador` / `fracciones.restar-distinto-denominador` |
| 5 | a fraction of an amount, alone | `fracciones.fraccion-de-una-cantidad` |
| 5 | anything else | `fracciones.problemas-con-fracciones` |

Only skills present in the platform's catalog are recorded.

When the session is reviewed, the family's summary (`session_reviews.guardian_summary`, and the notice made from it) is the engine's report, word for word. The supervisor's review still records its next step and flags, not its own summary. A session that ended before anything happened has no engine report and is summarized by the supervisor as before.
