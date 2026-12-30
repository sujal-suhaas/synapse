# Run a relay episode

Open the [local command center](command-center.md) and choose **Interaction → Simulation**. The two courses are original. The lab runs locally and needs no game, recording, network service, tensor runtime or trained policy.

Use **Relay playback** for scripted episodes. **Policy study** opens [separate CPU training results](../experiments/relay-policy.md) for the shorter approach drill.

## First run

1. Start with **Switchyard**, **Reactive escort**, seed 17 and a 288-step limit. The console prepares this example on entry. Press **Play**. The cyan runner must stay on the green relay for twelve decisions, or 0.75 seconds. The orange sentry can interrupt the attempt. Solid hatched blocks are cover.
2. Select **Spectator** to see the relay and sentry through cover. Return to **Runner view** to hide unseen contacts and the destination. The visible static floor plan is an operator aid. The actor's observation contains 13 sampled wall ranges and two masked vectors. Sight rays illustrate those samples. The shaded fan interpolates between rays and is approximate near corners.
3. Pause and use **Previous step**, **Next step**, or the frame slider. The arrow keys move a focused slider by one decision. Home and End jump to either end. Press an event to revisit its frame. Open **Decision inputs** for the applied control and the current pose, cooldown and ranges. Frame zero precedes the first action.
4. Choose **Courier**, then **Run episode**. On this seed, compare its defeat with the reactive runner's capture. **Straight line** drives into cover until timeout. On **Foundry**, compare **Hold position** with **Courier**. The hold controller stops at the last waypoint before the relay. All are scripted and receive a predetermined route card. No model is learning from these episodes.
5. Change the seed to shift cover and potentially reverse the route vertically. **Mirror** swaps left and right. Apply settings with **Run episode** or **Headless**. Set a short step limit, for example 10, to see a truncated rollout. Reset playback rewinds the current recording. A new run starts from its own initial state.

## Record and check

**Headless** computes the same episode without display frames. Choose a view to reconstruct the episode from the action recording. A slow browser may skip drawing some frames in real time. Single stepping and scrubbing still access every decision.

**Save trace** downloads a JSON recording containing the setup, simulator version, scenario binding, ordered actions and per-frame digests. **Open trace** replays a file under 256 KiB through the paired local API. **Verify replay** reruns the current recording and preserves the playhead. A mismatch stops reconstruction and reports the first failing frame and expected version. The earlier episode stays visible. Never edit digests to conceal a difference.

Match the simulator revision, course definitions, interpreter and platform when reproducing a trace. Floating point calculations and trigonometry can differ across platforms. Trace verification detects divergence. It cannot authenticate the author. The service stores no uploaded recordings.

## Verify on Windows

From the checkout root with the [development profile](local-setup.md) and a built console, run the following.

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q tests/simulation tests/api/test_simulation.py
python -B tests/ui/verify_simulation.py
.\.venv\Scripts\python.exe -I -B scripts/bench/relay.py
```

The [sustained benchmark](../benchmarks/relay.md) adds `--sustain`. Use external power and an idle worker. The optional [Gymnasium adapter](../../src/synapse/simulation/env/gym_adapter.py) uses the existing CPU profile's NumPy and typing extensions. Its checker needs three small wheels in a separate ignored directory. The commands below provision that directory only on a fresh machine after checking the dependency budget. Skip the install if already prepared.

```powershell
python -m pip install --isolated --no-cache-dir --no-deps --only-binary=:all: --no-compile --target .runtime/install/gym-check gymnasium==1.4.0 cloudpickle==3.1.2 Farama-Notifications==0.0.4
.\.venv-cpu\Scripts\python.exe -I -B tests/simulation/check_gym.py
```

The [interface specification](../../specs/17-simulation-engine.md) defines units, action order, masks, rewards and ending conditions.
