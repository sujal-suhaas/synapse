# Why did half the frames work?

The [Beacon Lane study](../experiments/beacon.md) displayed a marker on one side of a lane. A tiny convolutional model found the side on every held-out frame. Repeating each even frame once also scored perfectly.

The first implementation supplied time to the skipped treatment alone during visual inference. We caught it by reading the input construction and added a check on the entire vector. Removing the extra signal and repeating both profiles left the scores unchanged.

The generator explains the result. It can change sides every fourth frame, and the reduced schedule still sees every change. A useful next timing study would place changes between retained frames. We also kept the [practice controls](../tutorials/vision.md) separate from fitting so a recording cannot silently become a training example.
