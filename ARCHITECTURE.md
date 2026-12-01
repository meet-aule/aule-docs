# Architecture

Moved from [`ARCHITECTURE.md` in aule-sw](https://github.com/meet-aule/aule-sw/blob/main/ARCHITECTURE.md) at 735df95, which keeps what is needed to build, run, test and configure it. Links to aule-sw point at its `main` branch.

## How a session thinks

Three things decide what happens in a session, and only one of them is in the conversation.

**The learner model** (`learning`) estimates, without a language model, the chance that a child answers a question on a skill correctly: a global ability, an offset per skill, a practice term, the difficulty of the question and forgetting over time. It is a pure function of the child's history of answers, so correcting an answer and reading again recomputes everything, and a guardian or teacher can override a skill directly. The same signal that moves the child moves the difficulty of the question, so difficulty calibrates itself as children answer. From this the model offers candidates for the next session: reviews that are due, skills in progress, and new skills whose prerequisites are mastered.

**Memory** (`memory`) is what the tutor knows about a child between sessions: short statements derived from a session, never the transcript, stored with an embedding in pgvector. The embedding model is any OpenAI-compatible endpoint; the compose file runs one locally, so a child's memories do not leave the server to be embedded. A memory that repeats an existing one is not stored twice.

**The supervisor** (`supervisor`) is a second language model that thinks about the child's learning so the tutor can spend its attention on the conversation. It never sits between the child and the tutor:

| When | What it does | Cost to the conversation |
|---|---|---|
| Before | Writes a brief from the learner model's candidates, the child's profile and their memories: what to work on, how to start, what to keep in mind | None: it is written ahead, right after the review of the session before, and a session that asks for the same takes it. Otherwise it is written while the person connects, and the tutor starts with the child's profile and gets the brief with its first turns. In a session the engine runs, the tutor reads only what the brief says about the child: there is no plan to follow there |
| During | Reads each turn after it happened, with the memories closest to what the child just said, and may write guidance for the tutor's next turns. Not in a session the engine runs, where the engine decides the tutor's next step | None: the agent reports turns in the background and never waits. Guidance arrives one turn late by design |
| After | Reviews the session to suggest next steps, memories, a note for the guardian and fixed-category flags. The next brief can cite the platform's checked attempts | None: both are jobs in the worker |

Everything the supervisor returns is validated and cut to size before it is used, a skill it invents is dropped from a plan, and the conversation reaches it as data, never as instructions.

## Decisions

| Decision | Why |
|---|---|
| Agent in Python | LiveKit Agents is developed in Python first: fixes and plugins land there before the Node port, and it has far more production use |
| Platform and worker in Rust | The learner model was already written in Rust; one binary runs the API and the worker, and it stays small on a cheap server |
| A supervisor beside the tutor, not in front of it | A second model in the path of every turn would add its latency to every answer. Out of the path it can be slower and smarter, and a failure costs nothing |
| Embeddings from a local model by default | A child's memories are the most personal data here; embedding them should not require sending them to a third party |
| JSON Schema contracts | The only way two languages can share types without one depending on the other |
| Modular monolith | A small team can run one service well; boundaries stay in the code, where they are cheap to move |
| Postgres as queue and event log | One database to back up and monitor, and events commit with the data they describe |
