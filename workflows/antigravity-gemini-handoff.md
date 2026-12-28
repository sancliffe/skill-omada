# Workflow: Antigravity & Gemini Skill Handoff

1. **Discovery & Guardrails**
   - Load `SKILL.md` and confirm read-only mode.
   - Specify target `site`, `symptom`, and optional baseline bundle path.
2. **Evidence Capture**
   - Run `python3 scripts/collect_diagnostics.py --site <site> --symptom <symptom> --out /tmp/omada_now.json`.
   - For offline/CI checks, pass `--fixture` or `--input <snapshot.json>`.
3. **Regression & Delta Analysis**
   - Compare against a prior capture using `python3 scripts/bundle_diff.py /tmp/omada_prev.json /tmp/omada_now.json`.
4. **Decision Output**
   - Cite exact counters, confidence scores, and one reversible verification command before any controller change.
