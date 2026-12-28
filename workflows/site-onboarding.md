# Workflow: Site Discovery & Onboarding

## Inputs
- `site`: Target Omada site name (existing or new)
- `mode`: `discover` (existing site inventory & readiness) or `onboard` (new site dry-run plan)
- `input_path`: Optional JSON site/controller snapshot

## Steps
1. **Baseline & Mode Check**
   - Confirm whether the site already exists on the controller or is a new deployment.
   - Keep execution in read-only/dry-run mode.
2. **Capture Site Profile**
   - Run `python3 scripts/site_onboarding.py --site <site> --mode discover --fixture --out /tmp/omada_site.json` (or `--input <file.json>`).
   - For new site onboarding, run with `--mode onboard` to produce an ordered, reversible adoption plan.
3. **Audit Readiness Gaps**
   - Check NTP sync, DNS/gateway reachability, management VLAN isolation, PoE headroom, DHCP scope sizing, and backup schedule.
4. **Approval & Execution**
   - Present the dry-run plan and rollback steps to the operator before applying any controller changes.
