# Aule documentation

The long documents of [Aule](https://meetaule.com), the open-source AI tutor for kids: design notes,
measurements, history and research. What a developer needs to build, run, test and configure the
server stays next to the code in [meet-aule/aule-sw](https://github.com/meet-aule/aule-sw), starting
with its [README](https://github.com/meet-aule/aule-sw/blob/main/README.md) and
[AGENTS.md](https://github.com/meet-aule/aule-sw/blob/main/AGENTS.md).

Each file here keeps the path it had in aule-sw, so a document's other half is at the same path
there. Links into the code point at aule-sw's `main` branch.

| Document | What is in it |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | How a session thinks (learner model, memory, supervisor) and the design decisions |
| [apps/platform/README.md](apps/platform/README.md) | People as FHIR R4, the plan written ahead, checked exercises, sessions run by the session engine |
| [apps/agent/README.md](apps/agent/README.md) | Hints, checking answers, the homework photo, answers to tap, the right-answer signal, intonation |
| [apps/agent/evals/pedagogy/README.md](apps/agent/evals/pedagogy/README.md) | How to read the synthetic pedagogy experiment |
| [apps/admin/README.md](apps/admin/README.md) | The console's pages: overview numbers, paid family costs, live sessions, families, passkeys |
| [apps/playground/README.md](apps/playground/README.md) | The family pages: the lesson board, a child's first steps, sounds, after a session, the cookie notice |
| [curriculum/README.md](curriculum/README.md) | How the catalogs were checked against MINEDU's programs, the changes and the doubts that remain |
| [engine/docs/spec-demo-web.md](engine/docs/spec-demo-web.md) | The session engine's rules, with the ids the code cites (in Spanish) |
| [research/student-performance](research/student-performance/README.md) | A reproducible grade-prediction benchmark on public data, with its own workflow |
| [Oral mathematics tutoring protocol](research/tutoria-oral/README.md) | Pilot in preparation. Study protocol in Spanish, teacher materials and reproducible synthetic checks |

## License

Apache License 2.0, as aule-sw. See [LICENSE](LICENSE).
