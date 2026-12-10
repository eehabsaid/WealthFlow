"""
Merges the per-job reports of a parallel E2E run into the one report the suite always produced
(test_reports/report.html + report.json) and prints the same final summary.

A job that left no report (crashed, killed, never started) becomes a FAIL step: nothing is ever
counted as passed unless its job actually reported it.
"""

from __future__ import annotations

import json
import os

from tests.core.reporter import QAReporter


def merge_reports(jobs, output_dir: str, started_at: float) -> QAReporter:
    reporter = QAReporter(output_dir=output_dir)
    reporter.start_time = started_at
    for job in sorted(jobs, key=lambda j: j.name):
        path = os.path.join(job.report_dir, "report.json")
        data = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        if data is None:
            reporter.add_step(f"job {job.name}", "System", "FAIL",
                              f"job stopped (exit {job.exit_code}) before it wrote a report - see _jobs/{job.name}/output.log")
            continue
        job_dir = os.path.basename(job.report_dir)
        for step in data["steps"]:
            shot = step.get("screenshot")
            reporter.add_step(step["name"], step["page"], step["status"], step["details"],
                              screenshot_path=os.path.join(output_dir, "_jobs", job_dir, shot) if shot else None,
                              duration_ms=step.get("duration_ms", 0))
        reporter.pages_visited.update(data.get("pages_visited", []))
        reporter.tabs_visited.update(data.get("tabs_visited", []))
        reporter.modals_opened.update(data.get("modals_opened", []))
        reporter.cruds_executed.extend(data.get("cruds_executed", []))
        reporter.exports_tested.extend(data.get("exports_tested", []))
        if job.exit_code != 0 and not any(s["status"] == "FAIL" for s in data["steps"]):
            reporter.add_step(f"job {job.name}", "System", "FAIL",
                              f"job exited with code {job.exit_code} without a failed step - see _jobs/{job.name}/output.log")
    return reporter


def print_summary(reporter: QAReporter, jobs, wall_seconds: float) -> None:
    html_path, json_path = reporter.generate_reports()
    cov = reporter.calculate_coverage()
    print("\n==================================================================")
    print("            FINAL REGRESSION TEST SUITE RESULTS                   ")
    print("==================================================================")
    print(f"  Coverage Metric Score: {cov['overall_percentage']}%")
    print(f"  Total Pages Swept   : {cov['pages_count']}")
    print(f"  Total Sub-Tabs Swept: {cov['tabs_count']}")
    print(f"  Total Modals Swept  : {cov['modals_count']}")
    print(f"  Total CRUD Runs     : {cov['cruds_count']}")
    print(f"  Total Exports Tested: {cov['exports_count']}")
    print(f"  Passed Steps        : {reporter.passed_count}")
    print(f"  Failed Steps        : {reporter.failed_count}")
    print(f"  Jobs run / failed   : {len(jobs)} / {sum(1 for j in jobs if j.exit_code != 0)}")
    print(f"  Wall-clock time     : {wall_seconds:.0f}s (sum of jobs {sum(j.seconds for j in jobs):.0f}s)")
    print(f"  HTML Report         : {html_path}")
    print(f"  JSON Report         : {json_path}")
    print("==================================================================")
    for step in reporter.test_steps:
        if step["status"] == "FAIL":
            print(f"  [FAIL] {step['page']} / {step['name']}: {step['details']}"[:600])
