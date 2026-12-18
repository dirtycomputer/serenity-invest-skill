import csv
import io
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
ASSETS = ROOT / "assets"


class ScriptTests(unittest.TestCase):
    def test_validate_skill_repo(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_skill.py"), str(ROOT)],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("Validation passed", result.stdout)

    def test_validate_skill_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)

            # 1. Valid multiline YAML description + relative reference
            valid_dir = tmp_path / "demo-skill"
            (valid_dir / "references").mkdir(parents=True)
            (valid_dir / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
            (valid_dir / "SKILL.md").write_text(
                "---\n"
                "name: demo-skill\n"
                "description: >-\n"
                "  First line of description\n"
                "  and second line.\n"
                "---\n\n"
                "See [guide](./references/guide.md).\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_skill.py"), str(valid_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            # 2. Broken local reference fails
            broken_dir = tmp_path / "broken-skill"
            broken_dir.mkdir()
            (broken_dir / "SKILL.md").write_text(
                "---\nname: broken-skill\ndescription: Test.\n---\n"
                "See [missing](./references/nope.md).\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_skill.py"), str(broken_dir)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("Broken local reference", res.stderr)

            # 3. Name > 64 chars fails
            long_name = "a" * 65
            long_dir = tmp_path / long_name
            long_dir.mkdir()
            (long_dir / "SKILL.md").write_text(
                f"---\nname: {long_name}\ndescription: Test.\n---\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_skill.py"), str(long_dir)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("64 characters", res.stderr)

            # 4. --allow-dir-mismatch works when folder is renamed
            renamed_dir = tmp_path / "custom-checkout-name"
            renamed_dir.mkdir()
            (renamed_dir / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Test.\n---\n",
                encoding="utf-8",
            )
            fail_res = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_skill.py"), str(renamed_dir)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(fail_res.returncode, 0)
            ok_res = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "validate_skill.py"),
                    str(renamed_dir),
                    "--allow-dir-mismatch",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok_res.returncode, 0, ok_res.stderr)

    def test_bottleneck_script_csv_and_markdown(self):
        csv_res = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "score_bottlenecks.py"),
                str(ASSETS / "sample_bottleneck_nodes.csv"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        rows = list(csv.DictReader(io.StringIO(csv_res.stdout)))
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["node"], "Advanced packaging")
        self.assertEqual(rows[0]["bottleneck_pressure_score"], "98.4")
        self.assertEqual(rows[0]["rating"], "Severe chokepoint")
        self.assertEqual(rows[-1]["node"], "AI application software")
        self.assertEqual(rows[-1]["rating"], "Not a bottleneck")

        md_res = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "score_bottlenecks.py"),
                str(ASSETS / "sample_bottleneck_nodes.csv"),
                "--format",
                "markdown",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("| Rank | Node | Bottleneck Score | Rating | Notes |", md_res.stdout)
        self.assertIn("| 1 | Advanced packaging | 98.4 | Severe chokepoint |", md_res.stdout)

    def test_bottleneck_rounding_boundary_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)

            # 4.248 * 20 = 84.96 -> rounds to 85.0 -> must rate as Severe chokepoint
            boundary_csv = tmp_path / "boundary.csv"
            boundary_csv.write_text(
                "node,demand_acceleration,supply_inelasticity,expansion_lag,"
                "supplier_concentration,qualification_difficulty,technical_difficulty,"
                "pricing_power,capital_intensity\n"
                "Boundary node,4.248,4.248,4.248,4.248,4.248,4.248,4.248,4.248\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "score_bottlenecks.py"), str(boundary_csv)],
                check=True,
                capture_output=True,
                text=True,
            )
            rows = list(csv.DictReader(io.StringIO(res.stdout)))
            self.assertEqual(rows[0]["bottleneck_pressure_score"], "85.0")
            self.assertEqual(rows[0]["rating"], "Severe chokepoint")

            # Short row (missing fields) produces a clean error
            short_csv = tmp_path / "short.csv"
            short_csv.write_text(
                "node,demand_acceleration,supply_inelasticity,expansion_lag,"
                "supplier_concentration,qualification_difficulty,technical_difficulty,"
                "pricing_power,capital_intensity\n"
                "Broken node,5,5\n",
                encoding="utf-8",
            )
            bad = subprocess.run(
                [sys.executable, str(SCRIPTS / "score_bottlenecks.py"), str(short_csv)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("is missing", bad.stderr)

            # Extra column produces a clean error
            extra_csv = tmp_path / "extra.csv"
            extra_csv.write_text(
                "node,demand_acceleration,supply_inelasticity,expansion_lag,"
                "supplier_concentration,qualification_difficulty,technical_difficulty,"
                "pricing_power,capital_intensity\n"
                "Extra node,5,5,5,5,5,5,5,5,unexpected\n",
                encoding="utf-8",
            )
            bad_extra = subprocess.run(
                [sys.executable, str(SCRIPTS / "score_bottlenecks.py"), str(extra_csv)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_extra.returncode, 0)
            self.assertIn("extra column", bad_extra.stderr)

    def test_company_script_tiers_and_evidence_gate(self):
        res = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "score_companies.py"),
                str(ASSETS / "sample_company_scores.csv"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        rows = list(csv.DictReader(io.StringIO(res.stdout)))
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["ticker"], "EHS")
        self.assertEqual(rows[0]["company_opportunity_score"], "81.4")
        self.assertTrue(rows[0]["rating"].startswith("Tier A"))
        self.assertEqual(rows[1]["ticker"], "EOL")
        self.assertEqual(rows[1]["company_opportunity_score"], "73.8")
        self.assertTrue(rows[1]["rating"].startswith("Tier B"))
        self.assertEqual(rows[2]["ticker"], "EOV")
        self.assertEqual(rows[2]["company_opportunity_score"], "54.6")
        self.assertTrue(rows[2]["rating"].startswith("Tier C"))
        self.assertEqual(rows[3]["ticker"], "ECS")
        self.assertEqual(rows[3]["company_opportunity_score"], "31.1")
        self.assertEqual(rows[3]["rating"], "Exclude")

        # Evidence gate: >=75 score with evidence_quality < 3 must cap at Tier B
        with tempfile.TemporaryDirectory() as tmp:
            gate_csv = pathlib.Path(tmp) / "gate.csv"
            gate_csv.write_text(
                "company,ticker,node,node_quality_scaled_1_to_5,revenue_exposure,"
                "evidence_quality,awareness_gap,operating_leverage,financial_quality,"
                "liquidity_fit,risk_penalty\n"
                "Hype Co,HYPE,Advanced packaging,5,5,2,5,5,4,4,5\n",
                encoding="utf-8",
            )
            gate_res = subprocess.run(
                [sys.executable, str(SCRIPTS / "score_companies.py"), str(gate_csv)],
                check=True,
                capture_output=True,
                text=True,
            )
            gate_rows = list(csv.DictReader(io.StringIO(gate_res.stdout)))
            self.assertGreaterEqual(float(gate_rows[0]["company_opportunity_score"]), 75.0)
            self.assertIn("capped: evidence_quality < 3", gate_rows[0]["rating"])

    def test_company_bottleneck_chaining(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            # Company CSV omitting node_quality_scaled_1_to_5
            linked_csv = tmp_path / "companies_no_nq.csv"
            linked_csv.write_text(
                "company,ticker,node,revenue_exposure,evidence_quality,"
                "awareness_gap,operating_leverage,financial_quality,"
                "liquidity_fit,risk_penalty\n"
                "Hidden Co,HID,Advanced packaging,4,4,5,4,4,3,5\n",
                encoding="utf-8",
            )

            # Chain directly from raw bottlenecks CSV
            res_raw = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "score_companies.py"),
                    str(linked_csv),
                    "--bottlenecks",
                    str(ASSETS / "sample_bottleneck_nodes.csv"),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            rows_raw = list(csv.DictReader(io.StringIO(res_raw.stdout)))
            self.assertEqual(rows_raw[0]["node_quality_scaled_1_to_5"], "4.92")
            self.assertEqual(rows_raw[0]["company_opportunity_score"], "81.4")

            # Chain from pre-scored bottlenecks CSV
            scored_nodes = tmp_path / "scored_nodes.csv"
            subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "score_bottlenecks.py"),
                    str(ASSETS / "sample_bottleneck_nodes.csv"),
                    "--output",
                    str(scored_nodes),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            res_scored = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "score_companies.py"),
                    str(linked_csv),
                    "--bottlenecks",
                    str(scored_nodes),
                    "--format",
                    "markdown",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("| 1 | Hidden Co | HID | Advanced packaging | 4.92 |", res_scored.stdout)

            # Unmatched node fails clearly
            bad_node_csv = tmp_path / "bad_node.csv"
            bad_node_csv.write_text(
                "company,ticker,node,revenue_exposure,evidence_quality,"
                "awareness_gap,operating_leverage,financial_quality,"
                "liquidity_fit,risk_penalty\n"
                "Ghost Co,GHO,Nonexistent node,4,4,4,4,4,4,5\n",
                encoding="utf-8",
            )
            bad = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "score_companies.py"),
                    str(bad_node_csv),
                    "--bottlenecks",
                    str(ASSETS / "sample_bottleneck_nodes.csv"),
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("not found in bottlenecks CSV", bad.stderr)

    def test_installer_clean_copy_and_self_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["CODEX_SKILLS_DIR"] = tmp
            subprocess.run(
                ["bash", str(SCRIPTS / "install_codex.sh")],
                check=True,
                env=env,
                capture_output=True,
                text=True,
            )
            installed = pathlib.Path(tmp) / "serenity-invest-skill"
            self.assertTrue((installed / "SKILL.md").exists())
            self.assertTrue((installed / "references" / "framework.md").exists())
            self.assertFalse((installed / ".git").exists())
            self.assertFalse((installed / "tests").exists())
            self.assertFalse((installed / ".github").exists())
            self.assertFalse((installed / "AGENTS.md").exists())

            # Self-overwrite guard: refuse if target == source
            self_env = dict(os.environ)
            self_env["CODEX_SKILLS_DIR"] = str(ROOT.parent)
            guard = subprocess.run(
                ["bash", str(SCRIPTS / "install_codex.sh")],
                env=self_env,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(guard.returncode, 0)
            self.assertIn("Refusing to overwrite source directory", guard.stderr)
            self.assertTrue((ROOT / "SKILL.md").exists())

    def test_package_script_clean_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Copy repo into a temp workspace so dist/ doesn't pollute ROOT
            repo_copy = pathlib.Path(tmp) / "renamed-repo"
            shutil.copytree(
                ROOT,
                repo_copy,
                ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"),
            )
            subprocess.run(
                ["bash", str(repo_copy / "scripts" / "package.sh")],
                check=True,
                capture_output=True,
                text=True,
            )
            zip_path = repo_copy / "dist" / "serenity-invest-skill.zip"
            skill_path = repo_copy / "dist" / "serenity-invest-skill.skill"
            self.assertTrue(zip_path.exists())
            self.assertTrue(skill_path.exists())

            with zipfile.ZipFile(zip_path) as zf:
                names = set(zf.namelist())
            self.assertIn("serenity-invest-skill/SKILL.md", names)
            self.assertIn("serenity-invest-skill/references/framework.md", names)
            self.assertFalse(any("/.git/" in n for n in names))
            self.assertFalse(any("/tests/" in n for n in names))
            self.assertFalse(any("/.github/" in n for n in names))
            self.assertFalse(any(n.endswith("AGENTS.md") for n in names))
            self.assertFalse(any(".DS_Store" in n for n in names))


if __name__ == "__main__":
    unittest.main()
