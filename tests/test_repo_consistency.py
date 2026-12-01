"""Static consistency tests for indian-hc-drafting-litigation repository."""
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

CASE_TYPE_SKILLS = [
    "anticipatory-bail-draft",
    "application-482-draft",
    "bail-draft",
    "civil-wp-draft",
    "contempt-petition-draft",
    "criminal-appeal-draft",
    "criminal-revision-draft",
    "criminal-wp-draft",
    "first-appeal-draft",
    "mact-draft",
    "mat-draft",
    "pil-draft",
    "second-appeal-draft",
]

AGENTS = ["reader", "format", "drafter", "verifier", "refiner", "overseer"]


def test_plugin_manifest_and_version_match_changelog():
    plugin_json = json.loads(
        (REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    for key in ("name", "version", "description", "repository"):
        assert key in plugin_json
    assert isinstance(plugin_json["repository"], str)

    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(r"^## \[([0-9]+\.[0-9]+\.[0-9]+[^\]]*)\]", changelog, re.M)
    assert match is not None
    assert plugin_json["version"] == match.group(1)


def test_all_13_case_type_skills_have_skill_and_format_from_user():
    for skill in CASE_TYPE_SKILLS:
        skill_dir = REPO_ROOT / "skills" / skill
        assert (skill_dir / "SKILL.md").is_file(), f"Missing SKILL.md for {skill}"
        assert (skill_dir / "format-from-user.md").is_file(), (
            f"Missing format-from-user.md for {skill}"
        )


def test_agents_use_tools_key_and_include_write_and_all_statutes():
    for agent in AGENTS:
        text = (REPO_ROOT / "agents" / agent / f"{agent}.md").read_text(encoding="utf-8")
        assert re.search(r"^tools:", text, re.M), f"{agent}.md missing tools: key"
        assert not re.search(r"^allowed-tools:", text, re.M), (
            f"{agent}.md still uses allowed-tools:"
        )
        if agent in ("reader", "format", "drafter", "refiner", "overseer"):
            tools_line = re.search(r"^tools:\s*(.+)$", text, re.M).group(1)
            assert "Write" in tools_line, f"{agent}.md missing Write in tools:"

    for agent in ("reader", "drafter", "verifier"):
        text = (REPO_ROOT / "agents" / agent / f"{agent}.md").read_text(encoding="utf-8")
        for statute in ("CPC 1908", "BNS 2023", "BSA 2023"):
            assert statute in text, f"{agent}.md omits {statute}"

    reader_text = (REPO_ROOT / "agents" / "reader" / "reader.md").read_text(
        encoding="utf-8"
    )
    assert "textutil" not in reader_text
    assert "/resume" not in reader_text

    overseer_text = (REPO_ROOT / "agents" / "overseer" / "overseer.md").read_text(
        encoding="utf-8"
    )
    assert "Vault-builder" not in overseer_text
    assert "vault-builder" not in overseer_text


def test_bench_config_placeholders_and_keys_are_aligned():
    template_text = (
        REPO_ROOT / "bench-config" / "bench-config-template.md"
    ).read_text(encoding="utf-8")
    for required_key in (
        "court_header_line",
        "annexure_letter_omissions",
        "respondent_annexure_prefix",
        "annexure_column_label",
        "counsel_place",
        "foot_of_pleading_requirements",
    ):
        assert required_key in template_text, (
            f"bench-config-template.md missing {required_key}"
        )

    jk_exemplar = (
        REPO_ROOT / "bench-config" / "exemplars" / "jammu-kashmir-ladakh-hc.md"
    ).read_text(encoding="utf-8")
    assert re.search(r"^court_header_line:", jk_exemplar, re.M)

    files_to_check = [
        REPO_ROOT / "skills" / "_hc_pleading_base" / "SKILL.md",
        REPO_ROOT / "skills" / "_drafting_common" / "SKILL.md",
        *(REPO_ROOT / "agents" / a / f"{a}.md" for a in AGENTS),
    ]
    stale_tokens = (
        "{{bench_config.court_header}}",
        "{{bench_config.section_header.",
        "{{bench_config.act_code_line_if_applicable}}",
        "{{bench_config.advocate_block_template}}",
    )
    for path in files_to_check:
        content = path.read_text(encoding="utf-8")
        for token in stale_tokens:
            assert token not in content, f"Stale placeholder {token} in {path}"


def test_legal_accuracy_and_packaging_checks():
    cwp = (REPO_ROOT / "skills" / "criminal-wp-draft" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "SECTION 482 / 528 BNSS" not in cwp
    assert "SECTION 482 OF THE CODE OF CRIMINAL PROCEDURE, 1973" in cwp

    apl_fmt = (
        REPO_ROOT / "skills" / "application-482-draft" / "format-from-user.md"
    ).read_text(encoding="utf-8")
    assert "R/W SECTION 482 FOR" not in apl_fmt
    assert "SECTION 482 OF THE CODE OF CRIMINAL PROCEDURE, 1973" in apl_fmt

    ca_skill = (
        REPO_ROOT / "skills" / "criminal-appeal-draft" / "SKILL.md"
    ).read_text(encoding="utf-8")
    ca_fmt = (
        REPO_ROOT / "skills" / "criminal-appeal-draft" / "format-from-user.md"
    ).read_text(encoding="utf-8")
    assert "BHARTIYA" not in ca_skill
    assert "BHARTIYA" not in ca_fmt

    cr_fmt = (
        REPO_ROOT / "skills" / "criminal-revision-draft" / "format-from-user.md"
    ).read_text(encoding="utf-8")
    assert "Article 131" in cr_fmt
    assert "limitation under S.397/442" not in cr_fmt

    reqs = (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "python-docx" in reqs
    base_dir = REPO_ROOT / "skills" / "_hc_pleading_base"
    assert (base_dir / "pair_md_to_docx.py").is_file()
    assert (base_dir / "pair_md_to_docx.sh").is_file()


def test_no_false_privacy_claims_or_working_copies_rule():
    common = (REPO_ROOT / "skills" / "_drafting_common" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    # The rule may name the old path only to forbid it ("NEVER copy ... to ~/.claude/working-copies/").
    for line in common.splitlines():
        if "~/.claude/working-copies" in line:
            assert "NEVER" in line or "never" in line, line

    for rel_path in (
        "README.md",
        "PRIVACY.md",
        "NOTICE.md",
        "README_GEMINI.md",
        "GEMINI.md",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert "Cloud LLM vendors never see your client's real PII" not in text
        assert "underlying AI model never processes raw personal data" not in text
