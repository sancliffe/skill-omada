# skill-omada-main (Diagnostics & Workflow Upgrade)

This archive packages diagnostic evidence collection, secret redaction, decision-tree scoring, and Antigravity/Gemini workflow files under `skill-omada-main/`.

## Quick Check
```bash
python3 skill-omada-main/scripts/collect_diagnostics.py --fixture --symptom wan_loss
python3 -m unittest discover -s skill-omada-main/tests -v
```
