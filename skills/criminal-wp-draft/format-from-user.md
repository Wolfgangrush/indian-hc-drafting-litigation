# Criminal Writ Petition — Format reference

🟡 **Place case-type-specific format text in this file.**

The user should paste their canonical Criminal Writ Petition master template into this file. The Drafter agent reads it as the authoritative source for statutory openings, prayer phrasing, counsel block layout, and other format-level conventions.

Until this file is filled, Format and Drafter fall back to the universal skeleton in `${CLAUDE_PLUGIN_ROOT}/skills/_hc_pleading_base/SKILL.md` plus the case-type metadata in `SKILL.md`. That fallback is sufficient for a first draft, but the user should review carefully before filing.

## What this file should contain

1. The exact court header line as used in your chambers (or `{{bench_config.court_header_line}}`)
2. The exact cause-title line wording (e.g., `CRIMINAL WRIT PETITION NO._______/<YEAR>`)
3. The statutory opening clause (Articles 226 / 227 of the Constitution of India read with Section 482 of the Code of Criminal Procedure, 1973 / Section 528 of the Bharatiya Nagarik Suraksha Sanhita, 2023 where applicable)
4. The party-block format (Petitioner ↔ Respondent State & Complainant/Authority)
5. The salutation opener
6. The narrative / grounds structure (constitutional violation, quashing / habeas corpus / preventive-detention challenge, alternative-remedy position)
7. The prayer opener, primary relief, interim stay / protection clause, and catchall prayer
8. The counsel block exact layout (per `bench-config.md`)
9. The Index table column ordering and headers
10. The Synopsis section ordering (Dates–Events → Points to be Considered → Acts & Rules → Citations)
11. The Stay Application format (where interim relief is sought)
