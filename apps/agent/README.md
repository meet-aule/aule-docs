# Agent

Moved from [`apps/agent/README.md` in aule-sw](https://github.com/meet-aule/aule-sw/blob/main/apps/agent/README.md) at 735df95, which keeps what is needed to build, run, test and configure it. Links to aule-sw point at its `main` branch.

## Mathematical hints and complete replies

Before asserting that one number is smaller, equal or larger than another, the
tutor uses `compare_numbers`. It compares bounded number literals with exact
rational arithmetic, without changing the registered exercise or revealing its
answer. Unsupported inputs return an unverified result. This is a tool for
comparisons, not a general calculator or a guarantee that every model statement
is correct; model adherence still needs evaluation.

The final reply is moderated as a whole, including every paragraph. Blank lines
are not treated as a boundary between reasoning and speech. Provider thinking
stays outside the text stream, and text from a step that calls tools remains
suppressed. A blocked or unavailable output gate still releases only a fixed
reply, never the unchecked paragraphs.

## Checking answers

While an exercise the tutor posed is open, the agent checks the child's answer
to it in code, not only when the model remembers to: once the turn has passed
every input gate, and before the model is asked. The model reads the result in
the conversation as a `check_answer` call and its output, as if it had made the
call itself. A turn the gates stop, a goodbye, a turn the session engine
answers and the show-work button are never checked in code. With
`AULE_EARLY_REPLY=1` no reply is asked early while an exercise is open, since
a request made before the check could not hold it; a reply asked before an
exercise opened (a pose of the reply before, still running) is dropped unheard
once the turn is checked, and asked again with the check in it. With nothing
open, early replies work as before. On the turns it checks, the check adds one
round trip to the platform before the model is asked, part of `first_audio_ms`.

The platform's reader of answers misreads some things today (a number said in
words such as "treinta y uno", an article read as 1, a question that uses the
exercise's numbers), so `answers` sends only two kinds of turn:

- a plain request for help with the exercise ("no sé", "no entiendo", "I don't
  understand", "dame una pista"), sent as the fixed "no sé" or "I don't know";
- an answer written in digits, as the child wrote it, without the exercise when
  they said it again.

To the platform a "no sé" is a hint spent, or a probe failed with the learner
model told, so a line is sent as one only when it says nothing else. "Ayuda",
"no puedo" or "I can't" are not help phrases, "no se" before a verb ("no se
ve", "no se escucha") is not "no sé", and a line with thanks, "sin ayuda", "por
qué", or any word beyond the ones that go with a request for help ("Ayúdame,
tengo miedo", "No sé, mi mamá dice que soy tonto", "I can't hear you") stays
with the model. So does the whole turn after one the gates stopped, or after
any other fixed line of the tutor's: "no sé" to "pide ayuda a un adulto" is
not about the exercise.

Everything else is left to the model, which is told to pass answers in digits:
questions, numbers said in words, reasoning with the exercise's own numbers,
negative numbers, answers to algebra. With speech recognition that writes
numbers as words, a spoken answer is therefore checked by the model; a request
for help is still checked in code. When a child brings an exercise with their
answer before any is open, the answer is checked right after the tutor poses
that exercise, if their words state it as posed.

A right answer to a smaller step the tutor asked ("6" after "¿cuánto es 3 por
2?" in 25 + 3 × 2) is not an answer to the exercise, and the platform would
count it as a wrong try. A lone value of one of the exercise's steps is
therefore left to the model, which is told to follow the checker only when the
reply answers the computation posed. Only the steps of the usual method are
known: a child who works with others (12 as the common bottom of 1/2 + 1/3)
and says one alone is checked as giving a wrong answer, and so is a model that
checks a step itself. So is a line about something else with one number in
digits ("tengo 10 años"), as when the model passes it itself. The fix belongs to
the platform's reader.

An answer to something else the tutor asked is no try at the exercise either,
and the platform would count it as one. So code checks nothing while the tutor
is off the exercise, and the model checks with its own `check_answer`, as it
does whatever code leaves to it:

- after a check whose answer has the tutor work a similar example with other
  numbers first (the platform's worked example, after the last hint), and after
  a pose the platform did not take (a comparison, say), while the exercise
  stays open behind it, until that exercise is posed again;
- in a turn after the tutor said or showed numbers other than the exercise's
  own and the values of its steps, in digits or in words: a worked example, a
  simpler one, a question of its own, the child's wrong answer said back. "Un",
  "una", "uno", "one" and "los dos" are not read as numbers.

The checker is called at most once per child turn and exercise: the model's own
`check_answer` on a turn already checked gets the same answer back. A failure, a
refusal or a timeout (1.5 s) is not retried, and the model reads that nothing
could check the answer, that this is no verdict, and that it must not tell the
child it is wrong or "not yet" unless it has worked it through with them
(`tutor.UNCHECKED`).
Each turn keeps its own check, and the tools of a reply read the turn that
reply answers, even when a message is typed, or the button pressed, while that
turn is checked: no check is lost, made twice or given to another turn's reply.
What goes to the platform is the child's own words, which it may record with the
attempt, so it goes only after every gate let the turn through. The logs carry
how the turn was read and how long the check took: never the words, nor the
checker's answer.

### A spoken correction in a homework problem

For a Spanish subtraction story, the homework checker takes the last clearly
stated remainder in a correction such as “Tengo ocho canicas y regalé tres.
Creo que me quedan seis… no, cinco. ¿Está bien?”. The independent solver sees
the story and the question; the platform compares its result with five.
Alternatives (“seis o cinco”) and changes of unit stay outside this shortcut.

To check this on a release, use a synthetic operator room and the same story
twice. First say “creo que me quedan seis”; expect a hint. Then pause briefly
after “seis”, say “no, cinco” before releasing the microphone, and expect
confirmation on that turn. Check the final transcription and the spoken reply
separately. The voice-path regression test also checks the value sent to the
verifier. Use synthetic speech for replay and keep learner audio out of reports.

### The learner's own arithmetic

A child who brings a computation has no exercise open: the platform refuses an
answer to it (409), and a model that judges arithmetic alone gets it wrong. In
the team's test session of 2026-11-30 (a synthetic student, typed turns) the
tutor pointed at a sum that was right when the slip was 7 × 36 = 152, then
refused the right 1692 three times, and the parent's summary said the child
could not add. So when no exercise is open, or while the tutor is off the
one that is (see above), `claims` verifies in code what the turn states, with
exact rational arithmetic, once it has passed every input gate:

- a result given for an operation the child wrote ("7 x 36 es 152", "47 x 36 =
  1692", "3/4 menos 1/8 son 5/8"), right or wrong;
- a number on its own that is the result of an operation at hand: one the child
  wrote in the last twelve messages, or one the tutor wrote and left without a
  result ("1440 más 252, ¿cuánto te da?").

After a turn the gates stopped, or any other fixed line of the tutor's, what
the child says may answer that line. The turn is then read on its own: a
result given for an operation written in it is still verified, and nothing
said before is at hand for a number on its own. The same holds for a word
problem with its proposed answer: whole in the turn it goes to the homework
verifier, and one that leans on an earlier turn does not. (On 2026-11-30 a
problem brought right after a stopped turn went unverified, and the right
answer unconfirmed.)

The model reads it as it reads any check, a `check_answer` call and its output:
which results are right and which are wrong, never a result the child did not
give. Its own `check_answer` with nothing open gets the same, from the words it
passes. Nothing of it goes to the platform, and the log has only how many
results were verified.

What cannot be judged exactly is left unjudged and never called wrong: a number
that matches no operation, a quotient without its remainder, a rounded decimal,
a mixed number, "6 octavos", an amount with a separator for thousands, a result
followed by a noun it may count, and every number said in words. An answer in a
sentence of its own ("Estoy haciendo 25 + 3 × 2. Me salió 56.") still waits for
the tutor to pose that exercise, as before, and the open exercise's own answer
stays with the platform, which counts the try and says nothing of right or
wrong in a probe. A problem the student brought is the exception (below).

When every number of a turn was verified and all were right, a reply that
refuses it is not said: the child hears a fixed line that says the result back
(«Sí, está bien: 47 por 36 es 1692.»), through the output gate like any reply,
and that line is what the conversation keeps and the platform's review reads.
A reply refuses when it says "todavía no" or "not yet", or asks again, and
names an operation that comes to a result the child just gave; or when it says
so and names no operation, after results given for what the tutor asked last
or for operations written in the turn. A reply that names another operation
moves on and is said, and so is one to a number that was only matched with an
earlier operation: it may have been a wrong answer to the tutor's question. The
log says a reply was replaced, never what the model wrote. A turn with a wrong
step, or with anything code did not read, is the model's to word.

### What the platform is told of the student's own work

The first two exercises of a session on a skill are diagnostic probes on the
platform ("do not say if the answer is right"), which withheld the verdict on
homework the tutor registered. So a pose says when the problem is the
student's own (`brought` in `POST /v1/agent/session/exercises`), and the
platform then tells right from wrong and gives the learner model nothing.
Code decides it from the last twelve messages (`claims.brought`), not the
model: the student wrote the operation before the tutor did; one line of
theirs has all its numbers before one of the tutor's has (a story); every
number in it comes from their own arithmetic; or it shares a number with an
operation they wrote first, which makes it a step of their problem that the
tutor asks. An exercise the tutor made up and the student only said again is
none of these. Two things code cannot tell stay probes: a problem the tutor
reads from the camera, and one told with its numbers in words.

While a brought problem is open it is still the student's own work: what a
turn states is verified as above, its result included, and when the turn
gives that result among other things the platform is told it, so that it
counts the try and closes the exercise when it is right. For a wrong one the
model also reads what the platform says to do. A turn that is only the answer
goes to the platform as any answer does.

What code verified of a turn goes to the platform with that turn (`verified`
on the child's turn in `POST /v1/agent/session/turns`, `claims.reported`): the
operation, the number the student gave and whether it is right, at most eight,
none longer than the platform takes. The review that writes the parent's
summary and the memories reads these above the tutor's words. They are the
facts of the student's own arithmetic and what the homework verifier found
for a proposed answer, whose verdict is therefore worked out before the turn
joins the conversation and not while its reply is said. A check the model
makes itself during its reply comes too late to go with the turn, and an
answer the platform's own checker judged is already known there.

The policy's one rule on analogies ([prompts.py](https://github.com/meet-aule/aule-sw/blob/main/apps/agent/src/aule_agent/prompts.py))
keeps the exercise's operations, their order and each number in its role: when
the exercise adds, everything in the story is put together, and nothing is
bought, spent, eaten or given away. Worked examples use different numbers.

## The homework photo

When the session engine waits for a photo of the child's homework (`awaits: "homework_photo"` in its answer), the button that shows work sends the camera's fresh frame to `homework`, never to the tutor's model. The tutor says «Veamos.» and answers the page at once. In the background one `claude-sonnet-5-5` call gets the frame and the question, which is the approved words (`homework.QUESTION`) with the session's course in them (`homework.question`):

- the frame is a JPEG of at most 1024 px, made in memory and sent once, with nothing marked for the prompt cache and nothing else in the request: no name, no conversation;
- thinking is off (`between_tools`), effort low, at most 256 tokens, and the answer is JSON in a fixed schema: what the photo shows, the highest level of the course's exercises in sight and how sure the model is;
- a refusal, an answer cut short, JSON that is not exactly the schema's, a value out of range or no answer within 8 seconds is `unavailable`, which carries no level.

Nothing the model writes is said or shown. The platform is told the outcome, and for a read the level and the confidence (`POST /v1/agent/session/homework`, 3 seconds), and the tutor says the engine's lines; when the platform does not take it, the fixed «No pude mirar tu tarea. ¿Me la muestras otra vez?», and the child can show it again. The frame is dropped once read. What the child says meanwhile waits for the engine to hear of the photo, up to 11 seconds. The log has each read's outcome and time, never the level, the confidence or the image, and the read's tokens are counted with the tutor's model calls, at the same price.

The agent always tells the platform it reads photos (`GET /v1/agent/session?homework=1`), with the talk button or without it: the web page has both the button and a camera. The platform caps what it is told (`AULE_ENGINE_HOMEWORK`, 0 by default) and grants nothing to a session on a device, which has no camera; an older platform ignores it, so nothing changes until the platform asks for a photo. What a photo is read against comes from the platform with the start (`homework`: the engine's topic and what each of its levels is about, from its bank), taken only when it is exactly that (`homework.course_from`). So the levels are described once, in the engine's level files, and a bank for another topic needs no change here; a platform that sends no course gets no photo read. Before it is turned on: one real call to the model, and an evaluation of about 50 labelled photos for accuracy, latency and the engine's threshold of 70.

## Answers to tap

Under a question with a few possible answers the page can show them as buttons ([`contracts/choices`](https://github.com/meet-aule/aule-sw/blob/main/contracts/README.md), on the text-stream topic `aule.choices`). Tapping one is the student's turn: the page sends its words as a typed message, so it passes both input gates like anything typed (`Tutor.typed`) and reaches the session engine or the model as typed words do; several marked go as one turn, joined by commas («1/2, 2/4»).

- **The session engine's** come with its lines (`script.Line.choices`): its fixed words, like the lines themselves, so they are not judged. They are sent once their line has been said to its end, and never for a line that was cut off, that the gate replaced (one that may repeat the student) or that belongs to an answer of the engine that is over.
- **The model's** come from its `offer_choices` tool (two to four short options, and `multiple`), in free sessions and in the turns the engine leaves to the model. They are checked as a visual is: against the contract, then by the gate on what the tutor says, before anything goes to the page; a refusal tells the model why. They are kept until that reply is over, and sent only if the reply passed the output gate with words in it and was heard to its end: a question the gate replaced with a fixed line, one the student cut off or a reply with no words gets none.

Only counts and kinds are logged: never an option.

## A right answer, told to the screen

When code has checked the answer a student has just given and found it right, the tutor tells the screen before it says so ([`contracts/right-answer`](https://github.com/meet-aule/aule-sw/blob/main/contracts/README.md#right-answers), on the text-stream topic `aule.right_answer`): the page plays a short sound, and the voice follows. The message is an id of its own and nothing of what was said. It is sent once for a turn of the student, after the turn passed both input gates and before its reply is voiced; the send is waited for 0.3 seconds at most, and one that fails costs the sound, never the turn (`Tutor._found_right`).

Code decides it, never a model's words, and no prompt says anything about it:

- **The platform's checker** returned `verdict: "correct"` for an exercise that is not a probe (`Platform.answer` keeps both; a platform that does not say `probe` is told nothing was right). That holds for the check made in code after the gates, for the answer a turn brought with the exercise its reply then poses, and for the model's own `check_answer`, where the answer checked is the one the model passed.
- **The student's own arithmetic** was verified with every number of the turn right, for what was just asked or written in that turn (`claims.Checked.right` and `direct`): the turns whose verdict no reply may refuse. A right number that only matches an earlier operation is left to the model, and so is anything said while a probe is open.
- **The homework verifier** agreed with the result they proposed (`verify_homework` returned true).
- **The session engine** said so (`"right": true` in its answer, or in the script for an answer typed on the page): its own check, in a stage that tells the student. The screen is told before the engine's lines are said.

Nothing is sent for a wrong answer, the right amount in another form, a hint, an answer nothing could check, or a question that finds the level (a probe, the engine's screening, its simulated exam). The log says only that one was told and what checked it (`checker`, `own_work`, `homework`, `engine`). [`evals/pedagogy/right_answer_signal.py`](https://github.com/meet-aule/aule-sw/blob/main/apps/agent/evals/pedagogy/README.md#whether-the-screen-is-told-of-a-right-answer) checks all of it on the real model.

## Intonation

Speech-to-text loses the tune of what was said, so `prosody.measure` takes it from the audio: whether the voice went up, down or stayed level at the end of an utterance, by rule (YIN pitch tracking in numpy, a few milliseconds of CPU per second of audio). A pronunciation drill compares it with `prosody.expected_pattern` of the sentence ("Is it raining?" rises). It is a pure function that does not log, store or send audio, and it is not wired into the tutor yet. It was checked on macOS synthetic voices, native and Spanish-accented, reading short sentences; not yet on real children's voices.
