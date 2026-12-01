# Regular Bail Application — Format reference

🟡 **Place case-type-specific format text in this file.**

The user should paste their canonical Regular Bail (Section 439 CrPC / Section 483 BNSS) master template into this file. The Drafter agent reads it as the authoritative source for statutory openings, prayer phrasing, counsel block layout, and other format-level conventions.

Until this file is filled, Format and Drafter fall back to the universal skeleton in `${CLAUDE_PLUGIN_ROOT}/skills/_hc_pleading_base/SKILL.md` plus the case-type metadata in `SKILL.md`. That fallback is sufficient for a first draft, but the user should review carefully before filing.

## What this file should contain

1. The exact court header line as used in your chambers (or `{{bench_config.court_header_line}}`)
2. The exact cause-title line wording (e.g., `CRIMINAL BAIL APPLICATION NO._______/<YEAR>`)
3. The statutory opening clause (Section 439 CrPC / Section 483 BNSS, 2023)
4. The party-block format (Applicant ↔ Non-Applicant / Respondent State)
5. The salutation opener
6. The narrative / grounds structure (custody period, antecedents, parity, non-absconding)
7. The prayer opener, bail condition readiness, interim bail clause, and catchall prayer
8. The counsel block exact layout (per `bench-config.md`)
9. The Index table column ordering and headers
10. The Synopsis section ordering (Dates–Events → Points to be Considered → Acts & Rules → Citations)
