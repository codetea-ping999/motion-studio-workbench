# Workflow and evidence / 制作・検証手順

Set a short, original 3-second visual target and agree on acceptance before choosing a generator. First test editing existing authorized media or silent synthetic fixtures, then isolate one generator at a time. Local GPU memory, unified-memory use, available storage, model checksum and exact settings are separate facts. The 66 GiB LTX-2.5 quick-start weights estimate is download/storage, not VRAM. For Desktop, upstream recommends NVIDIA >=24 GiB VRAM (32 recommended) and macOS 26+ on Apple Silicon with >=48 GB for every job (32 advertised minimum). Low hardware-check thresholds do not imply feasibility. Open-Sora main reports H100/H800 timings; do not extrapolate to consumer GPU without proof. Check thermal load and stop on OOM.

| Gate | Required actual evidence | Reject when |
|---|---|---|
| rights | Source provenance, intended use, model and asset licenses, consent for identifiable persons | Unclear asset origin, unauthorized face/voice/music, unreviewed service |
| scope | Exact version/checkpoint hashes, environment, expected deliverable, approved budget | Wrong version, missing rights, unapproved cloud fallback |
| preflight (generation only) | Spec snapshot, free memory/disk, local endpoint, executable/weights verification | Unknown checkpoint, resource conflict or unexplained networking |
| generation (generation only) | Actual short-clip run, model/settings, duration, logs, consumed resources | OOM, invalid frames, or result only from unapproved cloud |
| review | Real frames and motion checked at start/middle/end, source identity, hands/edges/flicker/temporal artifacts, audio sync if applicable | Broken identity, hand/face/artifacts, missing intended action, wrong timing |
| edit | Timeline/trim/layers, export logs, source unchanged | Export missing, source overwritten or wrong cut/sound |
| export | Real codec/resolution/frame count/duration, decoded playback, audio track/sync or declared silence | Invalid container, black frame, A/V mismatch, missing frames |
| final-human | Reviewer + explicit decision; publication is a distinct permission | Missing review, unresolved defects, rights uncertainty |

`template` creates empty receipts, not fabricated measurements. Fill them from observed evidence and use `check` to validate completeness. A complete receipt is **not** proof that its claims are true. Independent actual artifact and rights review still required. Never auto-repair more than twice without review.
