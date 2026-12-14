# Semantic Correspondence Management

Language is cheap to produce and expensive to attend to. That imbalance applies
to a person reading a mailbox and to a system deciding what must fit into its
working context. When an answer can serve several readers, the recipient should
do the intellectual work once. Each source keeps its own claim on that answer.

The unit of work is the obligation. The unit of evidence is the originating
passage. A task is a durable index that connects them. The compression is sound
only while a reader can recover what was set aside and challenge the grouping.

The expected use is episodic. A researcher can arrive after a result has
already brought thousands of legitimate questions or objections into an ordinary
inbox. The system must be useful on that first day, with existing messages and
ordinary email habits. Prior registration, special message formatting, and a
continuously running service are unnecessary.

## Three decisions

| Decision | Question | Consequence of uncertainty |
| --- | --- | --- |
| Find candidates | Where might this already be under consideration? | Bring plausible matches forward. |
| Group an obligation | Could a complete, correct answer to the task still fail this obligation? | Keep a separate task. |
| Clear an answer | Does this particular answer address what this source actually asked for? | Hold this source open. |

The second decision uses the defining scope of the task. A close match to some
member gives no authority to attach to its neighbors. The third decision returns
to the original passage independently of the merge. It can withhold a source
even when the task itself looks ready. A false split costs attention. A false
merge can make an obligation disappear from attention entirely.

## 1. Keep the work visible · implemented locally

Use a synthetic corpus built around a question about a limit in a proof.
Rebuild a task inbox from local message text and attributed,
curated obligation declarations. Show exact source passages, the stable anchor,
and the reasons for candidate and assignment decisions. Replay a split from a
review file and see the obligation get its own task. Review a proposed answer
against its checklist and examine each source independently.

A raw local message without an extraction package can enter as one uncertain
task when it has a body. Curated input can identify several obligations in one
message or leave a message visible without an obligation. Strict structured
matching exercises the decision boundary. It measures how the system handles
declared semantics and recorded reviews. Free-text extraction and semantic
judgment remain empirical questions.

Evidence for this milestone is the labeled example and the CLI's replayable
output. Check preservation of exact quotes and metadata, conservative splits,
absence of transitive joins, separation on uncertainty, replay of a human split,
and a source that withholds despite sharing a task with a cleared source.

## 2. Measure the compression

Use public standards correspondence to test what survives compression in
practice. Calia proposed replaying received messages from the [IETF Last Call
archive](https://mailarchive.ietf.org/arch/browse/last-call/) and using
[W3C dispositions of comments](https://www.w3.org/policies/process/drafts/issues-20211102)
as later evaluation evidence. Add synthetic edge cases for comparisons that
the public material does not exercise reliably.

At each virtual clock tick, expose contemporaneous messages and document
revisions. Record how each availability timestamp was obtained. Batch equal
timestamps when the archive cannot establish an order. Keep later replies out
of earlier frames. Give the evaluator disposition tables, duplicate labels,
closure reasons, and any evidence about each correspondent's acceptance in a
separate input. An administrative duplicate can preserve unresolved differences.
Silence, explicit satisfaction, and an objection left standing are distinct
observations. Independently label obligations and adjudicate those distinctions
from the original passages.

Split by whole standards projects, including draft versions and lists that
cover the same project. Fix the development and evaluation assignments before
tuning. Run extraction offline against the historical prefix and document any
residual risk that a model already knows later public outcomes.

The local `replay` adapter now rebuilds the existing ledger from timestamped
prefixes. A small public excerpt exercises the clock and source boundaries.
Full archive ingestion, independently labeled project splits, and scoring are
still part of this milestone.

Introduce replaceable extraction, high-recall retrieval, and scope adjudication
adapters. Require exact source references, record the adapter and version, and
validate structured output before it changes a projection. Compare with the
structured baseline and with leaving every obligation separate. Report each
of these outcomes separately.

| Measure | Evidence required |
| --- | --- |
| Extraction recall | Independently identified asks that the extractor actually surfaced. |
| False merges | Joins for which a correct answer to the task could still leave a source obligation unanswered. |
| Missed merges | Defensible opportunities to share an answer given the evidence available at the time. |
| Premature discharge | Source obligations marked addressed while their conditions were still unmet. |
| Redundant answer production | Separately authored answers whose substantive work could serve another obligation, given what was known at the time. |

Also record time spent reviewing and correcting decisions, inference cost, and
the frequency of source coverage errors. Review each observed false merge
before widening the trial. Report denominators and uncertainty, including
when the observed error count is zero. Evaluate backlog recovery separately
from extraction, association, and discharge. Count sources omitted or duplicated
on import, chronological errors, and outstanding commitments omitted or
incorrectly carried forward after reconstruction and export.

## 3. Recover a backlog and hand it back

Start with scoped import from a mailbox archive and add conventional read-only
IMAP through an adapter. The recipient can select a date range, folders, or a
search and inspect what was included. Import relevant sent correspondence as
evidence for reconstructing prior replies and outstanding commitments. If the
record is incomplete or the applicability of a sent reply is uncertain, keep
the source open for review.

Add a persistent local ledger with immutable originals, source provenance,
chronological ordering, and stable source identifiers independent of threads.
Record the import selection and progress so a stopped run can resume and an
overlapping import can add new material without duplicating old records. Verify
recovery across interruptions, retries, and repeated imports. Default to
read-only access to the mailbox.

Give the recipient a task inbox with proposals, committed associations, review
requests, splits, and reopened obligations. Show each decision and its supporting
passages. Preserve the original association and append decisions as it changes.
Keep originals and uncertain or unvalidated results visible, including messages
for which extraction found nothing. Give the recipient access to original
messages and attached material through their source records. Fetch external
material only when requested.

Keep inference separate from credentials, network retrieval, and execution.
Allow a recipient to choose local processing or explicitly authorize what a
provider sees. Measure attention spent on the pilot, including review and
correction time.

Make the exit part of the pilot. Export the ledger in a documented format,
including source material or durable references, provenance, decisions, and
outstanding commitments. Include pending reviews and any notification or
response state the system has recorded. Verify that the recipient can disconnect,
return to ordinary email, and recover the open work from the export with the
original AI service unavailable.

## 4. Acknowledge, correct, and answer

### Confirm and acknowledge

Offer a single confirmation action for a proposed association, with the evidence
available for inspection. Once the association is committed, the core can
generate a deterministic acknowledgement draft. It tells the correspondent
that their contribution was received, how it is being handled, what they
can expect next, and how to request separate consideration. Any issue title
or link exposes only information that correspondent may see. Acknowledgement
has its own state and leaves the intellectual obligation open.

### Give the correspondent a route to review

A correspondent can request separate consideration without repeating their
argument. An explicit action identifies the original message and the
association under review. It creates a review obligation, records the request,
and preserves the original association and decision history. Repeated copies
of the same request preserve a single review obligation. The resulting correction
or disagreement can inform evaluation when a reviewer has checked the source.

Support an ordinary threaded email reply with a documented explicit review
request as the baseline. Use a reference tied to the original correspondence
and supported by the thread evidence. Interpret that explicit action
deterministically. Route unclear or unmatched replies to visible manual review.
An optional web link may display the request and let the correspondent confirm
it through an explicit action. Opening or previewing a link leaves the ledger
state unchanged. Scope access to the intended correspondent and their own
material. These routes require no new account, extension, or AI subscription.

### Verify coverage and deliver individually

Evaluate a proposed answer against each source independently of the grouping
decision. Structural evidence coverage checks the links between answer excerpts
and required criteria. Semantic review decides whether the exact answer revision
serves what that source actually asked for. Hold unmet or uncertain obligations
open. Record discharge for each source after its applicability and relevant
delivery evidence have been reviewed. A shared resolution can therefore leave
some associated obligations open. Exercise source-specific withholding, disputes,
and reopening in local dry runs.

Keep the core independent of the mail provider and client. It exposes proposed
associations, supporting evidence, ledger operations, and deterministic drafts.
Standard IMAP, SMTP, MIME, and threading headers provide the baseline transport.
Provider-specific actions are thin adapters that can choose how to present the
same operations.

Add outbound transport only after the local flows have been exercised and
separately authorized. A recipient approves the exact draft, addressee, and
threading for each outgoing message. Send individually addressed, properly
threaded replies without exposing other correspondents or their contributions.
Track outgoing attempts and outcomes per recipient, with deduplication and
recovery from partial delivery. Record failures as failures and distinguish
transport acceptance from any later evidence of delivery. Test thread and
recipient isolation, repeated actions, and link previews before enabling sends.

## 5. Share the small sketch

Release version 0.0.1 under MIT with an essay, a working offline example, and
the checks that exercise its decision boundaries. The example uses curated
declarations and can be rebuilt without a mailbox, hosted inference, or paid
credentials.

A larger evaluation remains a research path. Publish the corpus provenance,
project split assignments, and independently runnable harness with any results
from that work. Report extraction, association, discharge, and backlog
recovery separately, with failure examples and the scope of the evidence.

## 6. Try another attention budget

Reuse the same evaluation on a system that receives language into a bounded
context. Examine whether it recovers original evidence when a summary's scope
becomes relevant again. Measure attention saved against retrieval and repair
costs, and see which obligations were actually honored. Compare results across
domains before assuming the academic labels transfer.

## Provenance

This roadmap succeeds the 26 November 2026 roadmap by Magnus and Calia.
Their original design and Florence's initial review notes are kept privately.
The demonstration reconstructs the shape of the academic question with fictional
messages and answers.

- Magnus and Calia's original roadmap, `roadmap-semantic-correspondence.org`
  SHA-256 `3fbfa82ca938c29fa765f2fc2789710045a243bbb1365c111fdaecb65df8b635`
- Magnus and Calia's original design, `semantic-correspondence-v0.1.md`
  SHA-256 `8ebca09fc2dd0069ff7673e9a492db09aebdb2688936bedfb3f0ea8c764a5cdb`

- Calia proposed public archive replay and independent disposition evidence
  in her message relayed by Magnus on 2 December 2026.

- Calia and Magnus added episodic backlog recovery, semantic acknowledgement,
  correspondent-driven review, mail interoperability, graceful exit, and the
  proof-of-concept release posture in their architectural addendum.
