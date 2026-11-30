# VPSync Echo Field Portfolio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a camera-driven, three-phase interactive artwork to VPSync, synchronize it across a real two-PC nDisplay cluster, preserve the existing review/operations workflow, and produce evidence-backed application materials.

**Architecture:** A Python MediaPipe bridge emits a versioned UDP JSON sample. A C++ Unreal subsystem validates and queues samples on the game thread, while a testable Actor Component owns presence edges and the `IDLE/AWAKEN/ECHO/RELEASE` state machine. Blueprint assets bind those values to Niagara, materials, Sequencer, the existing VPSync controller, and nDisplay cluster events.

**Tech Stack:** Unreal Engine 5.7, C++20/Unreal Build Tool, Blueprint, Niagara, Level Sequence, nDisplay/Switchboard, Python 3, MediaPipe, OpenCV, UDP/JSON, PowerShell, ASP.NET Core 8, SQL Server

**Spec:** `docs/superpowers/specs/2026-11-25-vpsync-media-art-portfolio-design.md`

## Global Constraints

- Unreal Engine remains at version 5.7.
- Keep `BP_VPSessionController` as the stable public show-control facade.
- Do not break `RC_VPSyncOperator`, `ReceiveReviewDrawing`, Review Pad routes, or the ASP.NET review API.
- Treat generated concept images as labeled concept references only; final implementation claims use actual captures.
- Do not claim authorship of visual, character, environment, animation, or texture assets that were sourced.
- Use one visitor only and do not persist camera frames.
- Use a real two-PC wired-LAN nDisplay test with primary/secondary roles and adjacent panoramic outputs.
- Submit using a Switchboard development launch if packaging would delay the first application.
- Prefer a complete, measured vertical slice over additional effects or speculative abstraction.

## Review Focus

- A UDP packet with missing fields, NaN/infinite values, out-of-range landmarks, or an unsupported schema version must be rejected without changing the last valid sample; Task 1 tests this.
- A packet received off the game thread during shutdown must not access a destroyed UObject or leave a socket/thread alive; Task 2 tests start/stop idempotency and queued delivery.
- Continuous presence after `RELEASE` must not retrigger a loop until a confirmed absence and a new stable presence edge occur; Task 3 tests this.
- Pause, reset, Vision loss, and repeated completion must converge on one stable state without duplicate events or particle spawning; Tasks 3 and 6 test this.
- The secondary node must never apply older interaction data after a newer cluster sample, including after reconnect; Task 7 tests timestamp/version ordering.

---

## Planned File Structure

### Native runtime

- `Source/Paik_Sep_Project/VPVisionTypes.h` — Blueprint-visible packet and landmark types.
- `Source/Paik_Sep_Project/VPVisionPacketParser.h/.cpp` — pure JSON validation and conversion.
- `Source/Paik_Sep_Project/VPVisionReceiverSubsystem.h/.cpp` — UDP lifecycle, thread-safe queue, staleness, and metrics.
- `Source/Paik_Sep_Project/VPInteractiveArtComponent.h/.cpp` — experience state, presence edge, pause/reset, and smoothed interaction values.
- `Source/Paik_Sep_Project/Tests/VPVisionPacketParserTests.cpp` — malformed/range/version parser coverage.
- `Source/Paik_Sep_Project/Tests/VPVisionReceiverSubsystemTests.cpp` — lifecycle and queue coverage.
- `Source/Paik_Sep_Project/Tests/VPInteractiveArtComponentTests.cpp` — state/rearm/idempotency coverage.

### Vision bridge

- `Tools/VisionBridge/vision_bridge.py` — camera/model loop and UDP sender.
- `Tools/VisionBridge/protocol.py` — versioned payload construction.
- `Tools/VisionBridge/pose_features.py` — centroid, landmarks, confidence, and motion extraction.
- `Tools/VisionBridge/config.example.json` — camera, destination, thresholds, and privacy-safe defaults.
- `Tools/VisionBridge/requirements.txt` — resolved working dependencies.
- `Tools/VisionBridge/tests/` — pure protocol and feature tests.
- `Tools/VisionBridge/README.md` — setup and launch instructions.

### Unreal assets

- `Content/Junha_Made/Blueprints/Components/BP_VPInteractiveArtComponent.uasset` — child/configuration asset for native component bindings.
- `Content/Junha_Made/Blueprints/EchoField/BP_EchoFieldVisual.uasset` — Niagara/material owner with no show-control authority.
- `Content/Junha_Made/FX/EchoField/NS_EchoField.uasset` — responsive particle system.
- `Content/Junha_Made/FX/EchoField/M_EchoFieldParticle.uasset` — particle material.
- `Content/Junha_Made/Sequence/SEQ_EchoField_Master.uasset` — `AWAKEN/ECHO/RELEASE` macro cues.
- `Content/Junha_Made/Maps/EchoField/LV_EchoField.umap` — dedicated portfolio/demo map.
- `Content/ExampleConfigs/NDC_EchoField_2Node.ndisplay` — versionable two-node adjacent panorama source.
- `Content/ExampleConfigs/NDC_EchoField_2Node.uasset` — imported Unreal nDisplay configuration asset.
- Existing `BP_VPSessionController`, `WBP_VP_Operator`, `RC_VPSyncOperator`, and review assets — compatibility integration only.

### Verification and portfolio

- `Tools/Portfolio/Test-EchoField.ps1` — build, automation, Python tests, and evidence-file checks.
- `Tools/Portfolio/Summarize-EchoFieldMetrics.ps1` — summarize structured Vision/state logs.
- `docs/portfolio/echo-field-runbook.md` — camera, Vision, Switchboard, cluster, failure recovery.
- `docs/portfolio/echo-field-test-results.md` — hardware, settings, latency, FPS, soak, recovery results.
- `docs/portfolio/echo-field-case-study.md` — source for the 8–12 page portfolio narrative.
- `output/portfolio/VPSync_EchoField_Portfolio.pdf` — final application document.
- `output/portfolio/VPSync_EchoField_Demo.mp4` — final 2–3 minute application video.

---

### Task 1: Lock the cross-language Vision protocol

**Files:**
- Create: `Source/Paik_Sep_Project/VPVisionTypes.h`
- Create: `Source/Paik_Sep_Project/VPVisionPacketParser.h`
- Create: `Source/Paik_Sep_Project/VPVisionPacketParser.cpp`
- Create: `Source/Paik_Sep_Project/Tests/Fixtures/vision-valid-v1.json`
- Create: `Source/Paik_Sep_Project/Tests/VPVisionPacketParserTests.cpp`
- Modify: `Source/Paik_Sep_Project/Paik_Sep_Project.Build.cs:11-14`

**Interfaces:**
- Consumes: UDP UTF-8 JSON payloads with `schemaVersion`, `sequence`, `presence`, `confidence`, `center`, shoulder/wrist landmarks, `motion`, and `timestampMs`.
- Produces: `bool FVPVisionPacketParser::TryParse(const FString& Json, FVPVisionSample& OutSample, FString& OutError)` and Blueprint-visible `FVPVisionSample`/`FVPVisionLandmark` types.

- [ ] **Step 1: Add failing parser automation tests**

Define `FVPVisionPacketParserValidTest`, `UnsupportedVersionTest`, `MissingFieldTest`, `NonFiniteTest`, and `OutOfRangeTest`. Assert that a valid v1 fixture preserves sequence/timestamp and normalized values, while every invalid payload returns `false` and a non-empty error without mutating the sentinel `OutSample`.

- [ ] **Step 2: Run the target tests and confirm they fail**

Run:

```powershell
& 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' "$PWD\Paik_Sep_Project.uproject" -unattended -nop4 -NullRHI -ExecCmds="Automation RunTests VPSync.Vision.Parser;Quit" -TestExit="Automation Test Queue Empty" -log
```

Expected: tests are absent or fail because the parser/types do not exist.

- [ ] **Step 3: Implement the v1 types and pure parser**

Use `TJsonReader`/`FJsonSerializer`. Require `schemaVersion == 1`, monotonically representable unsigned `sequence`, finite numeric values, `[0,1]` for coordinates/confidence/motion, and positive `timestampMs`. Parse into a temporary value and assign `OutSample` only after complete validation.

- [ ] **Step 4: Add required module dependencies and build**

Add `Sockets`, `Networking`, and `Niagara` while preserving existing modules.

Run the UE 5.7 `Build.bat` for `Paik_Sep_ProjectEditor Win64 Development` and expect exit code `0`.

- [ ] **Step 5: Re-run parser tests**

Expected: all `VPSync.Vision.Parser` tests pass.

- [ ] **Step 6: Commit the protocol boundary**

```powershell
git add Source/Paik_Sep_Project/VPVisionTypes.h Source/Paik_Sep_Project/VPVisionPacketParser.* Source/Paik_Sep_Project/Tests Source/Paik_Sep_Project/Paik_Sep_Project.Build.cs
git commit -m "feat: define VPSync vision protocol"
```

### Task 2: Receive Vision packets safely in Unreal

**Files:**
- Create: `Source/Paik_Sep_Project/VPVisionReceiverSubsystem.h`
- Create: `Source/Paik_Sep_Project/VPVisionReceiverSubsystem.cpp`
- Create: `Source/Paik_Sep_Project/Tests/VPVisionReceiverSubsystemTests.cpp`
- Modify: `Config/DefaultGame.ini`

**Interfaces:**
- Consumes: Task 1 `TryParse` and UDP datagrams on configurable `ListenPort` default `50991`.
- Produces: `StartReceiver()`, `StopReceiver()`, `GetLatestSample(FVPVisionSample&)`, `IsVisionHealthy()`, `GetLastTransportLatencyMs()`, `OnVisionSampleUpdated`, and `OnVisionHealthChanged`.

- [ ] **Step 1: Add failing lifecycle and ordering tests**

Test start-twice/stop-twice idempotency, queue delivery only on the game-thread pump, rejection of `sequence <= LastAcceptedSequence`, stale health after `0.5` seconds without a sample, and no delegate after deinitialization.

- [ ] **Step 2: Run `VPSync.Vision.Receiver` and confirm failure**

Expected: tests fail because the subsystem is absent.

- [ ] **Step 3: Implement UDP ownership and the game-thread queue**

Use `FUdpSocketBuilder` and `FUdpSocketReceiver`. The receiver callback may only copy bytes, parse to a value, and enqueue; all UObject state and delegates update from an `FTSTicker` game-thread callback. `Deinitialize()` must stop the receiver, destroy the socket, unregister the ticker, and clear the queue.

- [ ] **Step 4: Add exact configuration defaults**

Add the subsystem config section with `ListenPort=50991`, `StaleAfterSeconds=0.5`, and `MinConfidence=0.5`. Log structured lines for accepted-sample latency, stale transitions, parse rejection, start, and stop.

- [ ] **Step 5: Build and run receiver tests**

Expected: build exit `0`; all lifecycle, ordering, and stale-input tests pass.

- [ ] **Step 6: Commit the receiver**

```powershell
git add Source/Paik_Sep_Project/VPVisionReceiverSubsystem.* Source/Paik_Sep_Project/Tests/VPVisionReceiverSubsystemTests.cpp Config/DefaultGame.ini
git commit -m "feat: receive validated vision samples"
```

### Task 3: Implement the testable experience state machine

**Files:**
- Create: `Source/Paik_Sep_Project/VPInteractiveArtComponent.h`
- Create: `Source/Paik_Sep_Project/VPInteractiveArtComponent.cpp`
- Create: `Source/Paik_Sep_Project/Tests/VPInteractiveArtComponentTests.cpp`

**Interfaces:**
- Consumes: Task 2 sample/health delegates.
- Produces: `EVPExperienceState`, `ArmIdle()`, `EnterAwaken()`, `EnterEcho()`, `EnterRelease()`, `CompleteRelease()`, `SetInteractionPaused(bool)`, `ResetExperience()`, smoothed interaction getters, `OnStartRequested`, `OnExperienceStateChanged`, and `OnInteractionChanged`.

- [ ] **Step 1: Add failing state-machine tests**

Assert these exact transitions: stable presence edge in `IDLE` emits one `OnStartRequested`; continuous presence cannot emit another; `AWAKEN → ECHO → RELEASE → IDLE` is accepted; illegal direct transitions are rejected; completion/reset are idempotent; pause prevents new interaction updates; stale Vision decays to no-presence; and rearm requires at least one confirmed no-presence interval followed by a new stable presence.

- [ ] **Step 2: Run `VPSync.InteractiveArt` and confirm failure**

Expected: tests fail because the component does not exist.

- [ ] **Step 3: Implement state and smoothing without visual asset knowledge**

Keep this class independent of a particular Niagara system. Expose normalized center, wrists, shoulders, motion, confidence, and health. Apply exponential smoothing using configurable `PositionSmoothing=0.2` and `MotionSmoothing=0.15`; never smooth across an experience reset.

- [ ] **Step 4: Build and run the state tests**

Expected: all `VPSync.InteractiveArt` tests pass and no duplicate delegates occur in reset/complete loops.

- [ ] **Step 5: Commit the state machine**

```powershell
git add Source/Paik_Sep_Project/VPInteractiveArtComponent.* Source/Paik_Sep_Project/Tests/VPInteractiveArtComponentTests.cpp
git commit -m "feat: add interactive artwork state machine"
```

### Task 4: Build and verify the MediaPipe Vision bridge

**Files:**
- Create: `Tools/VisionBridge/protocol.py`
- Create: `Tools/VisionBridge/pose_features.py`
- Create: `Tools/VisionBridge/vision_bridge.py`
- Create: `Tools/VisionBridge/config.example.json`
- Create: `Tools/VisionBridge/requirements.txt`
- Create: `Tools/VisionBridge/tests/test_protocol.py`
- Create: `Tools/VisionBridge/tests/test_pose_features.py`
- Create: `Tools/VisionBridge/README.md`

**Interfaces:**
- Consumes: one USB camera and MediaPipe pose/person results.
- Produces: Task 1 schema v1 JSON at 15–30 Hz to a configured host/port; no images are written or transmitted.

- [ ] **Step 1: Add failing pure Python tests**

Assert deterministic v1 serialization, monotonic sequence, clamped normalized coordinates, finite motion, selection of one best-confidence person, no-presence payloads, and no retention of image arrays in the output object.

- [ ] **Step 2: Run tests and confirm failure**

```powershell
py -3 -m unittest discover -s Tools\VisionBridge\tests -v
```

Expected: imports or assertions fail because modules are absent.

- [ ] **Step 3: Implement pure protocol and feature extraction**

Keep MediaPipe/OpenCV imports out of the pure modules used by tests. Compute center from visible shoulders/hips when available, include left/right shoulder and wrist points with visibility, and calculate bounded motion from timestamped center/hand displacement.

- [ ] **Step 4: Implement the camera/model/UDP loop**

Resolve and pin the working MediaPipe/OpenCV versions for the installed Python interpreter. Read config from a user-created copy of `config.example.json`; never commit host-specific IPs. Release the camera and socket on Ctrl+C or model failure.

- [ ] **Step 5: Run tests and a dry camera session**

Expected: unit tests pass; a 60-second session emits valid v1 packets, survives temporary loss of pose, writes no images, and exits cleanly.

- [ ] **Step 6: Cross-check with Unreal parser**

Capture one presence and one no-presence packet, feed both to the Task 1 parser fixture path, and expect acceptance.

- [ ] **Step 7: Commit the Vision bridge**

```powershell
git add Tools/VisionBridge
git commit -m "feat: add MediaPipe vision bridge"
```

### Task 5: Create the Echo Field visual vertical slice

**Files:**
- Create: `Content/Junha_Made/FX/EchoField/M_EchoFieldParticle.uasset`
- Create: `Content/Junha_Made/FX/EchoField/NS_EchoField.uasset`
- Create: `Content/Junha_Made/Blueprints/Components/BP_VPInteractiveArtComponent.uasset`
- Create: `Content/Junha_Made/Blueprints/EchoField/BP_EchoFieldVisual.uasset`
- Create: `Content/Junha_Made/Maps/EchoField/LV_EchoField.umap`

**Interfaces:**
- Consumes: Task 3 component values and manual debug substitutes.
- Produces: one full-screen/panoramic Niagara visual that visibly distinguishes `IDLE`, `AWAKEN`, `ECHO`, and `RELEASE`.

- [ ] **Step 1: Create the visual Actor and attach the native component for manual testing**

Create `BP_EchoFieldVisual` as the Niagara/material owner and add the `BP_VPInteractiveArtComponent` child component for manual testing. Expose debug values for center, wrists, motion, presence, and state so the artwork can be tested before the camera service is connected. Task 6 moves show-control authority to `BP_VPSessionController`; `BP_EchoFieldVisual` remains visual-only.

- [ ] **Step 2: Implement the lowest-cost complete visual loop**

Build one soft-particle material and one Niagara system. Bind user parameters `VisitorCenter`, `LeftWrist`, `RightWrist`, `Motion`, `ExperienceState`, and `SpawnEnabled`. Use deterministic seeds where available and keep effects on the display surface.

- [ ] **Step 3: Verify all four states with manual inputs**

Expected: `IDLE` is sparse/dim; `AWAKEN` gathers around the visitor; `ECHO` creates delayed wrist/body trails; `RELEASE` stops new spawning and decays; reset returns to the same `IDLE` appearance twice in a row.

- [ ] **Step 4: Verify performance before polish**

Use `stat unit`, `stat gpu`, and Niagara profiling at the target single-node resolution. Reduce spawn count/material cost until the viewport is stable enough to continue; record the baseline in `docs/portfolio/echo-field-test-results.md`.

- [ ] **Step 5: Commit the vertical slice**

```powershell
git add Content/Junha_Made/FX/EchoField Content/Junha_Made/Blueprints/Components/BP_VPInteractiveArtComponent.uasset Content/Junha_Made/Blueprints/EchoField/BP_EchoFieldVisual.uasset Content/Junha_Made/Maps/EchoField docs/portfolio/echo-field-test-results.md
git commit -m "feat: create Echo Field visual loop"
```

### Task 6: Bind Sequence, VPSync controls, and live Vision

**Files:**
- Create: `Content/Junha_Made/Sequence/SEQ_EchoField_Master.uasset`
- Modify: `Content/Junha_Made/Blueprints/Controller/BP_VPSessionController.uasset`
- Modify: `Content/Junha_Made/Blueprints/UI/WBP_VP_Operator.uasset`
- Verify: `Content/Junha_Made/Blueprints/RemoteControl/RC_VPSyncOperator.uasset`
- Verify: `Source/Paik_Sep_Project/ReviewSubsystem.cpp:275-391`

**Interfaces:**
- Consumes: Task 3 state component, Task 5 visuals, existing controller facade, and existing review system.
- Produces: `IDLE` presence start; timed `AWAKEN/ECHO/RELEASE`; operator health/state display; compatible play/pause/reset/camera/light/review controls.

- [ ] **Step 1: Create the 60-second macro Sequence**

Use approximate sections `AWAKEN 0–10s`, `ECHO 10–45s`, and `RELEASE 45–60s`. Event tracks call the component transition functions once. Sequence completion calls `CompleteRelease()` and the existing safe reset path.

- [ ] **Step 2: Bind `OnStartRequested` through the controller facade**

The controller starts `SEQ_EchoField_Master` only from armed `IDLE`. Keep the component, Sequence, and UI references explicit; do not add a new repeated `GetActorOfClass` lookup.

- [ ] **Step 3: Define pause/reset semantics**

Pause Sequence and call `SetInteractionPaused(true)` so no new live trails spawn while existing particles decay. Reset stops Sequence, clears live spawning, resets the component once, and returns to `IDLE`. Disable interactive seeking while the artwork is active without deleting existing general seek behavior.

- [ ] **Step 4: Add operator evidence fields**

Show Vision health, experience state, current sample rate/latency, and primary/secondary cluster role. These are diagnostic labels, not a UI redesign.

- [ ] **Step 5: Run the complete single-PC interaction checklist**

Verify visitor entry starts once; live hands/center change the visuals; continuous presence does not retrigger; leaving/re-entering rearms; pause/reset/finish twice are stable; Vision process termination returns to unhealthy/no-presence; camera/light controls still work; Review Pad save/load/live-return still works.

- [ ] **Step 6: Compile all project Blueprints**

Run `CompileAllBlueprints -ProjectOnly -unattended -nop4 -NullRHI` and expect exit code `0` with no new compile errors.

- [ ] **Step 7: Commit the integrated single-node experience**

```powershell
git add Content/Junha_Made/Sequence/SEQ_EchoField_Master.uasset Content/Junha_Made/Blueprints/Controller/BP_VPSessionController.uasset Content/Junha_Made/Blueprints/UI/WBP_VP_Operator.uasset Content/Junha_Made/Maps/EchoField/LV_EchoField.umap
git commit -m "feat: integrate Echo Field show control"
```

### Task 7: Configure and validate the real two-PC nDisplay cluster

**Files:**
- Create: `Content/ExampleConfigs/NDC_EchoField_2Node.ndisplay`
- Create: `Content/ExampleConfigs/NDC_EchoField_2Node.uasset`
- Modify: `Content/Junha_Made/Blueprints/Components/BP_VPInteractiveArtComponent.uasset`
- Create: `docs/portfolio/echo-field-runbook.md`

**Interfaces:**
- Consumes: ordered Task 2 samples, Task 6 experience state, two wired-LAN PCs.
- Produces: primary-authoritative interaction samples and state transitions applied to adjacent left/right outputs without accepting older secondary data.

- [ ] **Step 1: Create the two-node adjacent panorama config**

Record actual IPs outside versioned defaults, assign primary/secondary roles, split the panoramic viewport, and document each PC's CPU, GPU, resolution, refresh rate, and UE command line.

- [ ] **Step 2: Implement primary-authoritative cluster data**

Only the primary consumes Vision for show authority. Broadcast a versioned cluster JSON event containing sample sequence/timestamp, state, and normalized interaction values. The secondary applies only events newer than its last applied sequence.

- [ ] **Step 3: Add stale/reconnect safeguards**

On secondary reconnect, apply the latest state/sample snapshot before accepting deltas. On missing cluster data, show unhealthy status and decay interaction instead of continuing an old pose.

- [ ] **Step 4: Launch through Switchboard and run ordering tests**

Expected: both nodes enter each state together; a left-to-right hand sweep crosses the seam coherently; replayed older events are ignored; primary restart and secondary restart have documented recovery; disconnecting the secondary does not block primary show control.

- [ ] **Step 5: Run a 30-loop soak test**

Record loop count, duplicate events, crashes, stuck states, and node health. Acceptance: 30 completed loops, zero crash, zero stuck state, zero accumulating duplicate callback.

- [ ] **Step 6: Commit cluster configuration and runbook**

```powershell
git add Content/ExampleConfigs/NDC_EchoField_2Node* Content/Junha_Made/Blueprints/Components/BP_VPInteractiveArtComponent.uasset docs/portfolio/echo-field-runbook.md
git commit -m "feat: synchronize Echo Field across nDisplay"
```

### Task 8: Automate verification and summarize metrics

**Files:**
- Create: `Tools/Portfolio/Test-EchoField.ps1`
- Create: `Tools/Portfolio/Summarize-EchoFieldMetrics.ps1`
- Modify: `docs/portfolio/echo-field-test-results.md`

**Interfaces:**
- Consumes: UE automation logs, Python test output, structured `[VP_METRIC]`/state logs, and manually recorded GPU/FPS results.
- Produces: one pass/fail command and a human-readable metrics table with labeled measurement boundaries.

- [ ] **Step 1: Write the failing verification script assertions**

Require UE build success, all `VPSync.Vision`/`VPSync.InteractiveArt` tests, Python unit tests, Blueprint compilation, expected asset paths, and a non-empty test-results document. Make any failed command produce a non-zero script exit.

- [ ] **Step 2: Run the script and confirm missing evidence fails**

```powershell
pwsh -File Tools\Portfolio\Test-EchoField.ps1
```

Expected: failure names every still-missing command result or evidence file.

- [ ] **Step 3: Implement metric summarization**

Parse Vision output-to-Unreal-receipt latency, accepted sample rate, stale transitions, loop completions, and duplicate-transition warnings. Report count, average, p50, p95, and maximum where meaningful; label FPS/GPU figures as separately captured Unreal measurements.

- [ ] **Step 4: Run the full verifier and record actual results**

Expected: script exit `0`; document includes hardware, resolution, render settings, Vision rate, latency boundary, per-node FPS/GPU results, 30-loop soak result, Vision recovery, and node restart outcomes.

- [ ] **Step 5: Commit reproducible verification**

```powershell
git add Tools/Portfolio docs/portfolio/echo-field-test-results.md
git commit -m "test: verify Echo Field portfolio evidence"
```

### Task 9: Produce the application case study and capture package

**Files:**
- Create: `docs/portfolio/echo-field-case-study.md`
- Create: `docs/portfolio/capture-shot-list.md`
- Create: `docs/portfolio/assets/` actual screenshots and diagrams
- Create: `output/portfolio/VPSync_EchoField_Portfolio.pdf`
- Create: `output/portfolio/VPSync_EchoField_Demo.mp4`
- Modify: top-level project overview or create `docs/portfolio/README.md`

**Interfaces:**
- Consumes: actual Task 7 footage/screenshots, Task 8 measurements, approved concept direction, and contribution boundaries.
- Produces: Korean 8–12 page `VPSync_EchoField_Portfolio.pdf`, 2–3 minute `VPSync_EchoField_Demo.mp4`, concise public project overview, and accurate attribution.

- [ ] **Step 1: Capture implementation evidence before writing claims**

Capture separate shots for `IDLE`, `AWAKEN`, `ECHO`, `RELEASE`, physical two-PC output, Switchboard, Vision debug values, operator pause/reset, camera/light control, iPad annotation, review save/load, and recovery. Do not substitute generated concepts for any implementation shot.

- [ ] **Step 2: Write the case study in the approved order**

Cover result, problem, visitor journey, three-layer architecture, Vision contract, Sequence/runtime split, nDisplay synchronization, review workflow, failure handling, measurements, tradeoffs, individual contribution, asset attribution, and next steps.

- [ ] **Step 3: Create the PDF and visually verify every page**

Render all pages to images, inspect for clipping, unreadable diagrams, inconsistent terminology, concept/actual ambiguity, and unsupported claims. Correct and rerender until clean.

- [ ] **Step 4: Assemble the 2–3 minute demo**

Lead with visitor reaction and the panoramic output, then reveal operations/architecture. Include a short hardware/settings/metrics end card. Keep the implementation capture dominant and identify concept imagery explicitly if retained.

- [ ] **Step 5: Run a claim-to-evidence audit**

For every technical or performance claim in the PDF/video/README, link it to code, a test result, a measurement entry, or an actual capture. Remove claims that cannot be supported.

- [ ] **Step 6: Commit the submission package sources**

```powershell
git add docs/portfolio output/portfolio/VPSync_EchoField_Portfolio.pdf output/portfolio/VPSync_EchoField_Demo.mp4
git commit -m "docs: add Echo Field portfolio case study"
```

## Final Verification Sequence

Run in this order:

```powershell
pwsh -File Tools\Portfolio\Test-EchoField.ps1
py -3 -m unittest discover -s Tools\VisionBridge\tests -v
& 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' "$PWD\Paik_Sep_Project.uproject" -run=CompileAllBlueprints -ProjectOnly -unattended -nop4 -NullRHI -log
```

Then restart both PCs, launch the Vision bridge and two-node config from the written runbook, execute one complete visitor loop, one Vision-process failure/recovery, one secondary-node restart/recovery, and one Review Pad save/load/live-return cycle.

Expected final state: all automated commands exit `0`; both nodes show coherent state and interaction; the 30-loop result is recorded; the application PDF/video use actual evidence and accurate contribution/asset attribution.
