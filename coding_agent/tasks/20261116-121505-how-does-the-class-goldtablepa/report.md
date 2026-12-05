# Task 20261116-121505-how-does-the-class-goldtablepa
Goal: How does the class `GoldTableParser` in `core/integrations/gold_price_api.py` work? List its methods and say what each one is for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
GoldTableParser (core/integrations/gold_price_api.py) is an html.parser.HTMLParser subclass that extracts the first <table> on the goldbullioneg.com price page into structured rows. It keeps state flags in_table / in_tr / in_td, a current_cell dict ({"text": ..., "data_val": ...}) and a rows list of cell lists. Its methods: (1) __init__ — calls the base init and initializes in_table, in_tr, in_td, current_cell, current_row, rows. (2) handle_starttag(tag, attrs) — enters table/row/cell modes: on <table> sets in_table; on <tr> starts a new current_row; on <td> starts a new cell and records its data-val attribute if present. (3) handle_data(data) — appends text to the active cell's text while inside a <td>. (4) handle_endtag(tag) — closes the current structure: </td> appends the finished cell to current_row, </tr> appends a non-empty row to self.rows, </table> clears in_table. The parsed result is read via the public attributes parser.rows / parser.in_table etc.; there is no other public API. It is used by fetch_gold_table_prices(), which feeds the page HTML into it, then walks parser.rows expecting at least 8 rows, each with a label cell plus buy/sell cells (data_val preferred over text), classifying rows by the عيار N (karat 24/22/21/18), دولار (USD/EGP) or أونصة/ounce labels, and raising ValueError if any required price is missing.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7298, out 428
