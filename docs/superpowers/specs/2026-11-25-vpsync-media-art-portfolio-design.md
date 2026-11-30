# VPSync Media-Art Portfolio Expansion Design

## Intent

Expand the existing VPSync Unreal Engine project into a compact, credible media-art portfolio piece for d'strict's developer opening. The project will keep VPSync's existing Sequencer, camera/light control, Remote Control, Review Pad, ASP.NET, and SQL work as the exhibition-operations layer, then add one audience-responsive artwork as the content layer.

The result must demonstrate both sides of the role:

- an Unreal Engine interactive exhibition experience that a visitor can understand visually; and
- a maintainable system that can run, control, review, recover, and synchronize that experience in an exhibition environment.

This is a maximum-speed portfolio expansion, not a new standalone product. The target is a complete, evidence-backed submission package after approximately five full working days, with submission occurring earlier if all acceptance evidence is ready.

## Why

The current project already demonstrates substantial exhibition-system engineering:

- Sequencer-based shot selection, playback, seeking, pause, reset, and completion handling;
- VCam, lens, camera-track, directional-light, and operator UI control;
- Unreal Remote Control and a browser/iPad Apple Pencil review workflow;
- C++ HTTP/JSON integration with an ASP.NET Core and SQL Server review service;
- nDisplay, Switchboard, and platform configuration;
- architecture analysis, recovery documentation, and iterative Git history.

However, the visible center of the project is currently sequence and operations control. That is strong evidence for content operations and system architecture, but weak evidence that the candidate can build an interactive media-art experience. The expansion therefore adds a small original artwork without disguising the existing control system as the artwork itself.

## Portfolio Positioning

Working title:

> **VPSync — Unreal Engine 기반 관객 반응형 미디어아트 운영·리뷰 시스템**

One-sentence description:

> 카메라 기반 관객 움직임을 실시간 시각 효과로 변환하고, 두 대의 nDisplay 노드에서 동기화하며, Sequencer 쇼 컨트롤과 원격 운영·리뷰·아카이빙까지 통합한 전시 시스템.

The portfolio must clearly distinguish:

- **Artwork layer:** the visitor-facing generative visual experience.
- **Show-control layer:** Sequencer state, cues, operator controls, and recovery.
- **Infrastructure layer:** Vision inference, network transport, nDisplay synchronization, Review Pad, API, and database.

## Goals

- Produce one visually coherent audience-responsive media-art experience.
- Reuse the existing VPSync controller, Master Sequence, operator UI, review flow, and backend wherever practical.
- Demonstrate an actual two-PC nDisplay cluster on a wired LAN.
- Integrate a pretrained Vision model with Unreal rather than training a custom model.
- Make the visitor's movement visibly affect Niagara and/or material parameters in real time.
- Keep Sequencer responsible for macro timing and cues while runtime systems own per-frame interaction.
- Demonstrate failure handling, reset, reconnection, and repeatable operation.
- Collect honest performance and latency measurements with hardware specifications.
- Produce a short demo video, an 8–12 page portfolio PDF, architecture diagrams, and a concise repository overview.

## Non-goals

- Building multiple artworks or a complete exhibition catalog.
- Training or fine-tuning a custom AI model.
- Supporting multiple simultaneous visitors in the first submission.
- Replacing the current Review Pad, ASP.NET API, or SQL persistence system.
- Rewriting the Blueprint-centered VPSync controller architecture before submission.
- Building Unity, robot, drone, AR, or VR features solely to match optional qualifications.
- Creating a long cinematic narrative or keyframing every visual response.
- Claiming real exhibition deployment when the evidence is a controlled two-PC test environment.

## Constraints

- Unreal Engine version remains 5.7.
- Two Windows PCs are available, connected by wired LAN, and can run the project.
- Existing project behavior must remain usable while the artwork is added.
- `BP_VPSessionController` remains the stable show-control facade for the first submission.
- The new work must not break `RC_VPSyncOperator`, `ReceiveReviewDrawing`, Review Pad routes, or the ASP.NET review API.
- The submission must use actual captured evidence; generated concept mockups are direction references only and must never be presented as implementation screenshots.
- Third-party assets and code must be credited where required.
- Portfolio claims must separate individual contribution, existing Unreal features, sample content, and newly implemented work.

## Approaches Considered

### 1. Reframe the existing VPSync system only

Present the current sequence, camera, Review Pad, backend, and nDisplay configuration without adding visitor-facing content.

**Tradeoff:** fastest, but it primarily proves exhibition operations and integration. It does not strongly demonstrate interactive media-art content development.

### 2. Add one artwork vertical slice to VPSync — selected

Keep VPSync as show control and add one loopable visitor-responsive installation. Use Sequence for phases and runtime Vision/Niagara logic for live response.

**Tradeoff:** adds several days of implementation and integration, but reuses most current systems and directly covers the largest portfolio gap. This provides the best evidence per unit of work.

### 3. Build a separate media-art project

Create a new Unreal project dedicated to a polished artwork.

**Tradeoff:** offers maximum visual freedom but discards the strongest existing system work, duplicates setup, and delays submission. Rejected for the first application.

## Selected Experience: Echo Field

`Echo Field` is a loopable panoramic installation where a visitor's presence awakens a field of light, and slow body movement creates delayed particle echoes across the display.

The concept is intentionally implementable with Unreal Engine 5.7, Niagara, dynamic materials, a camera-based pretrained pose/person model, and nDisplay. It avoids effects that exist physically in the gallery; all generated visuals remain on the LED/display surface and may reflect naturally in the rendered environment.

### Experience states

#### `IDLE` — indefinite

- Sparse deep-blue and white particles breathe slowly.
- Vision detection remains active.
- No visitor-specific trail is rendered.
- A stable presence signal starts the experience.

#### `AWAKEN` — approximately 10 seconds

- The Master Sequence begins.
- Light gathers near the visitor's normalized horizontal position.
- Camera, lighting, sound, and global visual intensity rise through authored cues.
- Live position input is accepted, but the response remains restrained.

#### `ECHO` — approximately 35 seconds

- The visitor's tracked position and motion energy drive the primary visual response.
- Niagara emission location, flow direction, trail intensity, and color blend update continuously.
- Delayed trails make slow arm and body movement legible on the panoramic wall.
- Operator pause/reset remains available.

#### `RELEASE` — approximately 15 seconds

- New live trails stop spawning or decay rapidly.
- Existing echoes disperse through authored Sequence curves.
- Audio and lighting return to their idle levels.
- Completion performs an idempotent reset and returns to `IDLE`.

## Interaction and AI Design

For the fastest credible integration, use a pretrained MediaPipe pose/person model in a small external Python Vision process.

The Vision process consumes a USB camera feed and emits only the normalized interaction features Unreal needs:

```json
{
  "presence": true,
  "confidence": 0.94,
  "x": 0.42,
  "y": 0.51,
  "motion": 0.37,
  "timestampMs": 1795590000000
}
```

Initial submission scope uses one selected person and does not retain camera frames. The builder may choose the exact MediaPipe task and smoothing constants based on available camera framing, provided the output contract and privacy behavior remain documented.

The interaction packet may extend the minimal fields with normalized shoulder and wrist landmarks. These points are used to make arm movement spatially legible; the centroid and aggregate motion value remain available as a stable fallback when individual landmarks are unreliable.

Transport should be low-overhead UDP on the local wired network. Unreal validates packet shape, range, timestamp freshness, and confidence before updating interaction state. Lost or stale input transitions safely toward no-presence instead of freezing the last visitor state.

## Unreal Runtime Design

Add a focused runtime boundary rather than placing packet parsing and interaction math directly in the main Event Graph.

Proposed responsibilities:

- `UVPVisionReceiverSubsystem` or an equivalent focused C++ runtime object:
  - receives UDP packets;
  - parses and validates JSON;
  - stores the most recent valid sample;
  - detects stale input;
  - exposes Blueprint-readable state and change events.
- `BP_VPInteractiveArtComponent`:
  - owns `IDLE/AWAKEN/ECHO/RELEASE` state behavior;
  - smooths normalized position and motion values for visuals;
  - updates Niagara and material parameters;
  - requests show transitions through the existing controller facade;
  - contains no network socket code.
- `BP_VPSessionController`:
  - remains the public show-control facade;
  - starts, pauses, resets, and completes the Master Sequence;
  - delegates artwork-specific behavior to the component;
  - preserves existing Remote Control and operator UI contracts.

The exact C++ class form is left to the builder after inspecting Unreal's lifecycle and threading needs. It must have one clear owner, close sockets safely, and avoid UObject access from a background thread.

## Sequence Ownership

Sequence owns macro behavior:

- state duration and transitions;
- lighting and audio cues;
- global intensity and color curves;
- entry/exit events for live interaction;
- final reset cue.

`IDLE` is an indefinite runtime state outside the timed Master Sequence. The Master Sequence begins at `AWAKEN` and owns `AWAKEN`, `ECHO`, and `RELEASE`. Returning to `IDLE` parks or stops the timeline at its reset position.

Runtime interaction owns micro behavior:

- current visitor presence and normalized location;
- motion intensity and filtered pose features;
- live Niagara spawn origin and directional response;
- stale-input fallback;
- operator-visible health state.

After `RELEASE`, the experience is not immediately retriggered by a visitor who never left. Rearming requires a confirmed no-presence interval followed by a new stable presence edge. The exact tested timeout is a builder decision.

During an interactive run, operator pause holds Sequence macro time and stops new live-response spawning while already-created trails may decay naturally. Interactive-mode seeking is disabled for the first submission; the existing seek behavior remains available outside the artwork flow and is not presented as part of the visitor experience.

The artwork must not keyframe all particle motion. It must remain visibly responsive when the visitor moves differently on repeated runs.

## Two-PC nDisplay Design

- Configure one primary and one secondary nDisplay node over the wired LAN.
- Use the first test topology as one panoramic canvas split into adjacent left and right outputs, with one PC driving each output. Record the actual monitor geometry, resolution, refresh rate, GPU, CPU, and network details before final capture.
- Launch and monitor both through Switchboard.
- Run the Vision receiver on the primary node only unless testing proves a simpler shared-input method is equally deterministic.
- Synchronize the validated interaction sample from primary to secondary using an nDisplay cluster event or another documented cluster-safe mechanism.
- Use a fixed or explicitly controlled random seed for shared visual behavior where needed.
- Verify that state transitions, interaction position, and visible effects match on both nodes.
- Record node disconnect/restart behavior and the operator recovery procedure.

The portfolio will report the actual hardware, resolution, render settings, network, and measured behavior rather than claiming an LED-wall deployment that was not performed.

The first submission may use a Switchboard-controlled editor/development launch. It must be labeled accurately; packaged-build distribution is future hardening rather than a blocker for the portfolio deadline.

## Existing System Reuse

The following existing capabilities remain visible in the final demo:

- Master Sequence and shot/state playback;
- operator play, pause, reset, and seek where appropriate;
- VCam/camera/lens and directional-light controls;
- Remote Control routes;
- screenshot capture and Review Pad drawing;
- ASP.NET review metadata and PNG archival;
- loading a stored review and returning to live mode.

The demo narrative should show the artwork first, then reveal the operational system behind it.

## Failure Behavior

- **No camera or Vision process:** remain or return to `IDLE`; show a clear operator health warning.
- **Malformed/stale UDP sample:** reject it, preserve process stability, and decay to no-presence.
- **Secondary nDisplay node unavailable:** primary remains controllable; record and demonstrate the restart procedure.
- **Review API unavailable:** artwork continues; review save reports failure without blocking show control.
- **Repeated reset or completion:** produce one stable `IDLE` state without duplicate playback or callbacks.
- **Visitor leaves during `ECHO`:** finish the current short experience unless the operator resets; do not snap immediately to black.

## Evidence and Measurements

Capture the following with scripts or repeatable steps where possible:

- both nDisplay nodes running the same experience;
- camera/Vision input driving normalized interaction values;
- repeated movement producing different live visual trails under the same Sequence phase;
- camera-to-Unreal sample latency and update rate;
- cluster state/parameter agreement;
- average and low-percentile frame rate for each node at the tested resolution;
- at least 30 consecutive experience loops without manual restart;
- Vision process termination and recovery;
- secondary node restart and recovery;
- review capture, annotation, save, load, and live return.

Targets are diagnostic goals, not claims:

- Vision updates: approximately 15–30 Hz;
- camera-to-validated-sample latency: preferably below 100 ms;
- stable visual frame rate: target 60 FPS, with the actual measured result and settings disclosed;
- 30-loop soak test: no crash, stuck state, or accumulating duplicate event binding.

If a target is missed, optimize only the measured bottleneck and report the final honest number.

The required latency measurement is Vision-process output timestamp to validated Unreal receipt. It therefore measures inference-output transport and parsing, not full camera exposure-to-photon latency. A separately labeled high-speed-video observation may be added if time permits.

## Portfolio Deliverables

### Demo video — 2 to 3 minutes

1. Visitor enters and awakens the artwork.
2. Movement produces live echoes across the display.
3. Wide shot proves the two-node output.
4. Operator pauses/resets and adjusts a camera/light control.
5. iPad Review Pad annotates a captured frame.
6. Saved review is loaded and returned to live mode.
7. Brief architecture and measurement summary closes the video.

### Portfolio PDF — 8 to 12 pages

1. Hero image and one-sentence result.
2. Problem and target exhibition experience.
3. Visitor journey: `IDLE → AWAKEN → ECHO → RELEASE`.
4. Three-layer architecture.
5. Vision AI and Unreal data contract.
6. Sequence versus runtime responsibility.
7. Two-PC nDisplay configuration and synchronization.
8. Review and archival workflow.
9. Failure handling and recovery.
10. Performance measurements and test conditions.
11. Technical decisions and tradeoffs.
12. Individual contribution and next steps.

### Repository/project evidence

- concise top-level overview or portfolio README;
- setup and two-PC launch instructions;
- architecture and data-flow diagrams;
- measurement procedure and raw summary;
- clear attribution and contribution notes;
- selected screenshots from the actual implementation.

Generated concept images may appear only in a clearly labeled `Concept` section until replaced by implementation captures.

The primary submission language is Korean with English technical terms where they improve precision. Outputs remain portable: PDF for the document, MP4 for the demo, and ordinary repository or web links without dependence on one application platform.

## Contribution and Attribution

The candidate directly built the VPSync system logic, primarily in Blueprint, including the sequence/show control, operator interactions, camera and lighting control, Remote Control integration, review workflow, and supporting server integration. GPT-assisted development may be described as part of the working method when relevant, but the portfolio claim rests on the candidate's ability to explain, test, debug, and extend the resulting system.

Visual, character, environment, and other content assets were not authored by the candidate unless a specific asset is separately documented. The portfolio must therefore:

- credit source assets and plugins where required;
- avoid claiming modeling, animation, texturing, or original asset production;
- distinguish asset assembly and system integration from asset authorship;
- emphasize newly built interaction behavior, architecture, data flow, testing, and operational recovery;
- retain prompts or AI-assistance notes only as process evidence, not as a substitute for technical explanation.

## Five-Day Maximum-Speed Sequence

### Day 1 — Visual vertical slice

- Create the panoramic wall artwork in one viewport.
- Implement `IDLE`, `AWAKEN`, `ECHO`, and `RELEASE` visual states with manual debug inputs.
- Establish a complete loop before adding camera input.

### Day 2 — Vision integration

- Add the MediaPipe process and UDP contract.
- Add Unreal validation, staleness handling, smoothing, and operator health display.
- Drive the finished visual slice with a live camera.

### Day 3 — VPSync integration

- Bind experience states to the Master Sequence and existing show controls.
- Preserve pause, reset, camera/light control, Remote Control, and review behavior.
- Run failure and repeated-reset checks.

### Day 4 — Two-PC nDisplay and stabilization

- Configure and launch primary/secondary nodes.
- Synchronize live interaction state.
- Measure performance and latency.
- Run disconnect, restart, and soak scenarios.

### Day 5 — Submission package

- Capture the final demonstration.
- Produce the architecture visuals and 8–12 page PDF.
- Write the concise project summary, individual contribution, and metrics.
- Submit as soon as all claims are supported by captured evidence.

If a day slips, reduce visual polish before removing live interaction, actual nDisplay evidence, failure behavior, or measurements.

## Acceptance Criteria

- A visitor can trigger and influence a complete loop without an operator driving the visuals manually.
- The same interaction is visibly coherent on two actual PCs running the nDisplay cluster.
- Runtime owns indefinite `IDLE`; Sequence controls the three timed macro phases `AWAKEN`, `ECHO`, and `RELEASE`, while live movement changes the result inside the interactive phase.
- Loss of Vision input does not crash or freeze the experience indefinitely.
- Existing operator, camera/light, Review Pad, API, and archive flows used in the demo still function.
- All portfolio screenshots and video clips representing the implementation are captured from the actual system.
- Performance numbers include test settings and hardware.
- The final package states what was reused, what was newly built, and what remains future work.

## Builder Decisions

The builder may decide the following without additional product approval:

- the exact MediaPipe task and Python package versions;
- concrete C++ class type and threading pattern for the UDP receiver;
- Niagara emitter organization and material implementation;
- smoothing constants, confidence threshold, and no-presence timeout after testing;
- precise durations within the approximate 60-second loop;
- naming refinements that do not change the public portfolio concept;
- which existing environment asset provides the fastest legally usable gallery backdrop.

## Approved Visual Direction

The approved concept direction is a dark, minimal contemporary gallery with one large panoramic display. The artwork uses deep blue, cyan, white, and restrained warm-gold particles. Visual intensity rises from sparse `IDLE` particles through a visitor-centered `AWAKEN`, reaches broad movement-driven trails in `ECHO`, and decays into delicate afterimages in `RELEASE`.

Four separate generated mockups established this direction. They are concept references, not evidence of implementation.
