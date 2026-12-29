# Before the first prediction

29 December 2026 · Foundation

Imagine watching a player move across a map from above. Pause the replay just before a turn. Someone draws a dot where the player will be half a second later. A second person takes a ruler and extends the last bit of the path in a straight line.

Which dot is closer when the replay starts again?

That is the first question behind SYNAPSE. A neural network gets to compete with the ruler. By starting with one visible mistake, we can show what a model learned, what the comparison actually measures and where the data leaves room for doubt.

## A small experiment with a demanding baseline

We chose Mirage for the proposed pilot. At 16 observations per second, the last two seconds supply 32 samples. A network would receive a short history of the player's own movement and orientation. The output is a horizontal displacement. Add it to the current position to get a predicted endpoint.

The ruler is a constant-velocity predictor. If someone moves steadily in one direction, it can be very hard to beat. We will also try staying still, fitting a linear model and training a feedforward network. The recurrent model earns its place if remembering a sequence improves a meaningful comparison.

[Try the three guesses on paper](../tutorials/first-prediction.md). The numbers are hypothetical. There is no trained SYNAPSE model yet.

## A mistake we could catch before training

An early draft allowed both the last observed position and the future position to sit slightly off the sampling grid. That sounded reasonable. It would preserve more examples. But a rule that projects exactly half a second ahead could be penalized on a perfectly straight path if the real interval was longer or shorter.

The primary pilot now requires two recorded positions exactly 500,000 microseconds apart on a verified clock. Off-grid cases get a separate analysis. If that rule leaves too few rows in real files, we will report the coverage problem and revisit the design before measuring model quality.

There is another way to fool ourselves. Two adjacent windows share almost their entire histories. Randomly sorting those windows into training and test sets could put most of the same event on both sides. We will group entire matches before generating windows. Anything opened for parser debugging stays out of the sealed test set. With five independent groups, three train the model, one guides choices and one tests the frozen comparison. One test match can expose mistakes in the procedure. It cannot settle how well this approach generalizes.

## The laptop shapes the design

The planned machine has a reported RTX 3050 Laptop GPU with 6 GB of graphics memory, 24 GB of system RAM and about 300 GB available. We have no measured training speed or memory peaks. The proposed GRU has 137,090 parameters under the initial feature definition. The rows around it may be the more expensive part of the experiment.

Consider ten streams over 30 minutes at 16 Hz. That is 288,000 rows before filtering. Storing 32 copies of much of that history in overlapping windows wastes space. The plan keeps each row once and assembles batches as needed. [The capacity note](../research/laptop-budget.md) makes those assumptions visible.

A laptop also goes to sleep, runs out of disk space and needs its browser closed. The [architecture](../diagrams/README.md) puts long jobs in separate processes and records progress locally. A pause will be confirmed only when there is a verified point to resume from. We will test that by interrupting a run.

## A replay is someone else's evidence

A match page can be visible without granting permission to train on its contents. [HLTV’s terms](https://www.hltv.org/terms) restrict data mining and automated access. We will need appropriate written clearance for that material or a separately authorized source. None was collected for this foundation.

Even a permitted replay may reveal information hidden from a player. The first encoder will exclude opponents and unknown visibility. The planned [prediction explorer](../architecture/command-center.md) will keep future movement hidden until forecasts are committed. Later experiments can study decisions in an original simulation where we control exactly what each actor can observe.

## What exists today

We wrote the design, the [research plan](../research/README.md), the [experiment protocol](../experiments/movement-protocol.md), and checks that tie the task graph to the written plan. The next milestone after owner review is a read-only inventory of the real laptop. We need to find out which sensors work, which runtime is available and where the budget has room. The first performance chart will have to wait for those measurements.
