# Changelog

## Unreleased (v1.5.15 Upstream Alignment & Hygiene)

- Fixed `.gitignore` to remove Markdown fence wrappers and ignore Omada export spreadsheets, support bundles, and archives.
- Verified `SKILL.md`, `references/cli-commands.md`, `references/vlan-and-certs.md`, and `references/python-api.md` against `tplink-omada-api` `1.5.15` (`pyproject.toml` and CLI commands).
- Expanded `SKILL.md` mutation guardrails to cover client block/reconnect and device reboot actions alongside VLAN, certificate, and firmware changes.
