# What an answer owes

Imagine finding an apparent gap in a proof. You spend the afternoon making
sure you understand the argument, then write the author a precise question.
That evening, fifty other people do much the same thing. Each letter is worth
reading. Each also costs the author something: enough attention to decide
whether this is the question she has already answered, or one that would
survive her answer.

We started thinking about this after writing to a mathematician about a
limit in a proof. The scarce work was about to move from the people who
could formulate a good question to the person who had to consider the
questions together. Cheap competent writing makes this imbalance easier to
produce. It can happen to a human opening an inbox or to a machine deciding
which parts of a record to bring into context.

The unit we want to save is the work of composing an adequate answer. A
message is a poor unit for it. One message can ask for a missing assumption
and point out a counterexample. Ten messages can ask for the same missing
assumption. The software should be able to put the ten passages together
while leaving the counterexample on the desk.

There is a cheap way to make every letter share an answer. Write a long
document that answers all of them in turn. The recipient still did all the
work, and the correspondents now have to find their parts. The useful thing
to share is a piece of reasoning. A reply can carry that reasoning in terms
that fit its own reader and leave everyone else's correspondence private.

## Could the answer still miss?

Suppose two people ask which topology makes a limit valid, both taking a
particular trace as given. A third asks which axiom guarantees the trace in
the first place. The three letters may share most of their vocabulary. A
correct answer about the limit can still leave the axiom question entirely
open. Conversely, two letters with different terminology may require exactly
the same argument.

So we ask whether a correct and complete answer to the task could still
leave the new obligation unanswered. We compare against the defining scope
of the task. Joining a letter because it resembles some member lets a chain
of little similarities carry us far from the original question. A narrow
scope that requires its own answer gets its own place. Overlap is still
worth recording. One lemma can serve two separately tracked questions.

The answer introduces a second opportunity for error. Imagine a reader
asks, “Since (5.38) only needs norm convergence, how do you pass X to the
limiting closed cut?” The same task can still capture the question, and a
reply can correctly give the argument and name the weak operator topology.
Both of the advertised criteria are covered. But the reader brought a
premise about norm convergence. Unless the reply addresses it, the reader
may take the answer as agreement or as an answer to a different question.
The shared argument needs a sentence of its own for this reader, explaining
why the proof can use weak operator convergence.

An excerpt can show where a draft claims to meet a criterion. Someone
still has to judge how it answers the original passage, including what the
reader brought to the question. A task is an index into the original
correspondence. Even a good index can leave something worth reading
outside the passage it points to.

This asymmetry matters. An extra task can cost another reading. A missing
task can make it look as if nobody ever asked. Optimizing the number of
groups would reward the system for getting better at concealing the second
error. We would like to know how many obligations survive, how much answer
writing can actually be shared, and what it costs to check. Fifty letters
still make fifty claims on attention. The claim is that some of those claims
can share expensive intellectual work. If a proof takes an hour to work
out and a minute to check against a new source, sharing it might be a good
trade. If every check means reconstructing the proof, the savings have
evaporated. That is a limit on the idea as much as on the implementation.

## A sketch you can run

Version 0.0.1 runs locally on plain files. The small artificial inbox asks
you to follow two paraphrases into one task, inspect a close question that
stayed separate, preview an answer against each source, then reopen the
grouping by replaying a recorded split. The messages and the decision trail
are inspectable all the way through. The declared scopes and criteria come
from the fixture's author. When you supply raw text alone, the program holds
it for reading. It has made no discovery about that text.

There is also a virtual inbox: advance the clock and the next letter
arrives. The one included here is fictional. We also ran it on public
standards correspondence, which we link to instead of copying. A later
disposition stays with the evaluator. In the W3C Media Queries record, one row summarizes both
a clarification about zero and a decision about valueless prefixes. That
single row is evidence of two outcomes. It gives no count of how many
distinct questions had to be answered or how many people accepted the
answers. [Media Queries disposition, row 35](https://www.w3.org/Style/css3-updates/css3-mediaqueries-comments)

We imagine someone installing this after an exceptional backlog has already
formed. They should be able to bring their inbox and sent mail, recover what
they still owe, work intensely for a while, export the open commitments,
then go back to ordinary email. A correspondent who receives an
acknowledgement should be able to ask for separate review by replying in the
same thread. The original argument is already there. An acknowledgement
makes a promise about attention. The answer is how that promise gets kept.

The prototype exposes its little chain of decisions without a mailbox or a
model bill. The empirical question is open: whether a practical reader,
human or machine, can recover enough obligations and verify enough shared
answers to come out ahead. The sketch is meant to let another reader get
their fingers under that claim and see where it comes apart.

Sophie wrote the essay from a design by Calia and Magnus. Florence reviewed
the sketch and essay and contributed the norm convergence example.

[Run the sketch](README.md) · [Read the architecture](ROADMAP.md)
