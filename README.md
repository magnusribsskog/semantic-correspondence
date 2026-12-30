# Semantic Correspondence Management — Research prototype

This project is published as a starting point for further research and implementation, not as a maintained end-user application.

An offline sketch for answering shared technical questions while keeping track
of what each correspondent actually asked. It comes with a short essay,
[What an answer owes](ESSAY.md), and an [architectural roadmap](ROADMAP.md).

It does not read your mail for you. You, or a tool of your own, write down
each question with its scope and what a good answer must cover. The software
groups the questions that one answer can serve, and marks each reply `withhold`
until someone has checked it against the original letter. It sends nothing itself.

## Start after the inbox floods

Whoops, you went viral and now your email is a mess. A paper or a project
found an audience, and questions are already piling up. This software is
designed to be brought in **after** the backlog exists. The recipient can
start with correspondence they already have. Their correspondents need no
account, extension, or special message format.

Version 0.0.1 demonstrates the workflow with a fictional inbox or local
correspondence supplied as JSON. The roadmap describes recovering an
existing inbox and accounting for replies already sent. This sketch
can already read a prepared corpus. Importing directly from a mailbox
remains future work.

## Run the demo

Clone this repository or download its source. From that directory, run
the demo with Python 3.10 or newer.

```sh
python3 -B -m scm demo
```

The demo follows a fictional inbox through grouping, source inspection,
answer review, and a reversible split. It ends by showing which work still
needs a cleared answer. It uses only the Python standard
library and reads files shipped with the sketch.

## Walk through the sample

These commands inspect the same run as JSON.

```sh
python3 -B -m scm --corpus examples/corpus.json inbox
python3 -B -m scm --corpus examples/corpus.json task task:cut-basis
python3 -B -m scm --corpus examples/corpus.json source mail-02
python3 -B -m scm --corpus examples/corpus.json check-answer examples/answer.json
python3 -B -m scm --corpus examples/corpus.json --reviews examples/reviews.json inbox
```

The inbox shows seven obligations in six tasks and lists two messages with no
indexed obligation. The two closed-cut paraphrases share a task. Questions
about axiom 5, representation dependence, and overlapping convergence
criteria retain their own tasks. The answer preview reports one source as
covered and withholds the other pending its own review. Applying the review
file puts the paraphrase in a separate task. Run without that file to recover
the original view. A review file maps an obligation ID to
`{"action": "separate", "reason": "..."}`. Nothing joins a task that was split
off by a review. A split may also change how later sources are assigned: one that
would have joined the task that was set apart gets a task of its own. The full `ledger` command includes every source and decision.
Each task in the inbox shows the words quoted from every letter in it, so that a
distinction lost in the labels can still be seen.

The example messages and proposed answer are fictional. The topic comes from
a question about a limit in a proof. The sample answer is fixture text for
testing the workflow.

## Use a local corpus

The corpus is a JSON object with a `messages` array. Each message requires
`id`, `sender`, `subject`, and `body` strings. Other JSON fields preserve
local threading, timestamp, attachment references, or other source metadata.
Use stable unique IDs and preserve input order to reproduce the same ledger.

With no `obligations` key, the inbox creates an uncertain reading task for
each nonblank body. Supply an `obligations` array to use curated declarations.
Each declaration needs `id`, `message_id`, `quote`, `topic`, `question`,
`scope`, and `criteria`. `examples/corpus.json` is a model to copy. The
quote must occur exactly once in the body, character for character; if any doesn't,
the program names all of them and stops. A field that is almost one of these, such as
`uncertian`, is refused. Scope and
criteria map names to descriptions. Two questions become one task only if their
`scope` and their `criteria` are the same, names and descriptions, word for
word: "the end date of v2 support" and "when v2 support ends" become two
tasks. The other fields may differ. Put every condition that could
change the answer in the scope or criteria. Mark a doubtful declaration `"uncertain": true`. An
empty array represents an explicitly indexed corpus with zero obligations.
The inbox flags messages with zero declarations. An omitted ask within a
partly indexed message still requires someone to read the original.

The preview accepts the task ID, answer text, declared scope, and an
`evidence` object mapping criterion IDs to exact excerpts. The structural
check verifies that each excerpt is present in the answer. Someone reviewing
the full source and the answer must still judge whether the answer serves
that source. Record their decision in `source_reviews`, keyed by obligation
ID, with `status` (`covered` or `withhold`), `reason`,
`answer_sha256`, and `source_sha256`. The preview prints the fingerprints
to use. Changes to the answer or source invalidate the corresponding review.
These records are local assertions by the reviewer.

This milestone validates the workflow with curated declarations and a
deterministic baseline. Free-text extraction, empirical semantic evaluation,
persistent incremental ingestion, and any mailbox integration are later work.

Run the workflow regression checks with `python3 -B -m unittest discover -s tests -v`.

## Replay an inbox

```sh
python3 -B -m scm --corpus examples/replay/fictional.json replay
python3 -B -m scm --corpus examples/replay/fictional.json replay --at 2026-01-01T12:00:00Z
```

The first command emits one JSON record per arrival time. The second shows
only the prefix at the first arrival. The adapter also ran on four excerpts
from the W3C Media Queries archive using preserved receipt times. That source
material lives at W3C. Its later disposition is separate from the replay's
incoming record. [First archive message](https://lists.w3.org/Archives/Public/www-style/2008Aug/0190.html) ·
[W3C disposition, row 35](https://www.w3.org/Style/css3-updates/css3-mediaqueries-comments)

A replay archive contains one `project_id` and a `messages` list. Each message
has the ordinary `id`, `sender`, `subject`, and `body` fields plus
`available_at`, a timestamp with a timezone. Optional `source_url` and
`in_reply_to` preserve archive provenance. Equal timestamps are presented
in one batch, in archive order. A cutoff is inclusive. The Python replay
function accepts an offline extractor that receives a copy of the messages
visible in that frame. The CLI uses uncertain reading tasks. Rebuilding each
prefix is suited to small development runs. Bulk ingestion and benchmark
scoring remain in the roadmap.

## License

The code, essay, and fictional fixtures in the standalone release are
available under the [MIT License](LICENSE). Linked standards records are
third-party material.
