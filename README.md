# Motion Studio Workbench

> Six verified upstream references for a controlled motion-production workflow. **A planning kit, not a video generator or installer.**

[日本語](README.ja.md) · [Source ledger](sources.lock.json) · [Decision gates](docs/WORKFLOW.md) · [Rights & safety](docs/RIGHTS.md)

| Layer | Source | GitHub code license metadata | Release API result |
|---|---|---|---|
| Orchestration | [Hypit](https://github.com/hypit-ai/hypit) | NOASSERTION / custom terms | v0.3.8 |
| Generative engine | [LTX-2](https://github.com/Lightricks/LTX-2) | Apache-2.0 (code only) | v1.6.3 |
| Generative UI | [LTX Desktop](https://github.com/Lightricks/LTX-Desktop) | Apache-2.0 (code only) | v1.3.5 |
| Research engine | [Open-Sora](https://github.com/hpcaitech/Open-Sora) | Apache-2.0 | v1.3; main discusses 2.0 |
| Editing GUI | [OpenCut](https://github.com/OpenCut-app/editor) | MIT | v0.3.0; main rewrite |
| Scripted editing | [editly](https://github.com/mifi/editly) | MIT | v0.15.0-rc.1 (RC tag) |

```mermaid
flowchart LR
   A[Rights-cleared brief and assets] --> B{Generation needed?}
   B -->|No| D[Edit/compose]
   B -->|Yes| C[Approved separate generator]
   C --> Q[Visual review]
   Q --> D
   D --> E[Export and verify]
   E --> F[Human approval]
```

## Choose the smallest useful stack

- **Existing clips**: editly first for repeatable editing; evaluate OpenCut separately on the exact released version. Nothing is installed by this repository.
- **Desktop generation experiment**: LTX Desktop is an upstream candidate, with separate model terms and actual device tests. No cloud fallbacks, analytics, remote controls or updates by default in an isolated review.
- **Research experiment**: choose LTX-2 *or* Open-Sora, not both as dependencies. Confirm model identity, GPU/memory/disk needs, model terms, and short-clip feasibility before downloading weights.
- **Agent planning**: Hypit is an inspiration for original, rights-cleared scenes and review gates only; its additional commercial conditions need separate review. No cloning or impersonation, scraped inputs, or automatic publication.

## Read-only CLI

Requires Python 3.11+ and no third-party Python modules. The tool reads the local source ledger and prints plans or validates receipt field completeness. It does not launch a generator, call an API, download anything, inspect personal media or publish a work.

```bash
python workbench.py validate
python workbench.py sources
python workbench.py plan --profile edit-existing
python workbench.py plan --profile desktop-generation --editor editly
python workbench.py template --profile research-generation --engine open-sora
python -m unittest discover -s tests -v
```

Source snapshots reviewed on 2026-12-30 UTC. All upstream READMEs are pinned to exact commits in the ledger; latest GitHub Release is a metadata field, **not a stability endorsement**. Model weights, API services, codec dependencies and asset rights have independent conditions. No upstream source, weights or media are bundled or executed. Real inference, compatibility, visual quality and licensing approval are all unverified.
