# Task 20261116-125719-what-is-core-views-report-view
Goal: What is `core/views/report_views.py` for? List its main functions or classes with one line each. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
core/views/report_views.py is a thin view layer that forwards report requests to generator classes in core/reports/report_generators.py. Main contents: ExportExcelWorkbookView (GET/POST → ExportExcelWorkbookGenerator); export_excel (login_required function view → same generator); GenerateReportView (POST → GenerateReportGenerator); SalaryReportView (GET/POST → core.reports SalaryReportView); BalanceReportView (GET → core.reports BalanceReportView); CertificateReportView (GET → core.reports CertificateReportView); FixedAssetPdfReportView (GET → FixedAssetPdfReportGenerator); FixedAssetExcelReportView (GET → FixedAssetExcelReportGenerator).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5330, out 222
