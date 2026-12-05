# Task 20261116-111821-what-is-ai-doc-engine-models-p
Goal: What is `ai/doc_engine/models.py` for? List its main functions or classes with one line each. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
ai/doc_engine/models.py builds the in-memory documentation tree for the app's auto-generated docs. It takes a capture manifest (pages, tabs, nested tabs, modals, screenshots) plus hand-written content (page descriptions) and assembles them into a hierarchy of DocNode objects. Main contents:

- DocNode (line 5): a single documentation node — id, title, purpose, navigation breadcrumb, steps, screenshots, children, route, is_admin.
- DocumentationModel (line 21): holds manifest + content, builds the node tree on init; exposes nodes and validation_warnings.
- DocumentationModel._auto_purpose (line 29): generates a generic purpose sentence for pages/tabs/modals lacking a hand-written description.
- DocumentationModel._get_stable_key (line 45): builds the stable route::tab::nested_tab::modal key used to look up content entries.
- DocumentationModel._build_tree (line 55): sorts pages by capture timestamp, maps each entry to a route/tab/nested-tab/modal node (creating intermediate nodes as needed) and links the final tree into self.nodes.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6936, out 286
