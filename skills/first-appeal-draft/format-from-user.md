# First Appeal (Civil) — Format reference

🟡 **Place case-type-specific format text in this file.**

The user should paste their canonical Civil First Appeal (Section 96 read with Order XLI CPC) master template into this file. The Drafter agent reads it as the authoritative source for statutory openings, prayer phrasing, counsel block layout, and other format-level conventions.

Until this file is filled, Format and Drafter fall back to the universal skeleton in `${CLAUDE_PLUGIN_ROOT}/skills/_hc_pleading_base/SKILL.md` plus the case-type metadata in `SKILL.md`. That fallback is sufficient for a first draft, but the user should review carefully before filing.

## What this file should contain

1. The exact court header line as used in your chambers (or `{{bench_config.court_header_line}}`)
2. The exact cause-title line wording (e.g., `FIRST APPEAL NO._______/<YEAR>`)
3. The statutory opening clause (Section 96 read with Order XLI of the Code of Civil Procedure, 1908)
4. The party-block format (Appellant ↔ Respondent(s) with lower-court designations)
5. The salutation opener and Court-Fees / valuation note
6. The Facts narrative and Grounds of Appeal structure (points for determination, trial-court errors)
7. The prayer opener, primary decree-reversal/remand prayer, and catchall prayer
8. The counsel block exact layout (per `bench-config.md`)
9. The Index table column ordering and headers
10. The Synopsis section ordering (Dates–Events → Points to be Considered → Acts & Rules → Citations)
11. The Stay Application and Condonation of Delay Application formats (where applicable)
