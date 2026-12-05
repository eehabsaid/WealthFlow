# Task 20261112-091020-explain-how-the-restore-servic
Goal: Explain how the restore service validates checksums before restoring data.
Status: ANSWERED

## Answer (no file changes were made)
The restore service validates checksums in `core/services/restore/manifest_phase.py` (`validate_manifest`), called by the `restore_data` management command as its second phase (after opening the .wfbackup zip). Steps:

1. It reads `manifest.json` from the archive (raises `CommandError` if absent). The manifest contains a `checksums` dict mapping each archive entry name to its expected SHA-256 hex digest — the same digests the backup command (`core/management/commands/backup_data.py`) computed with `sha256_of_bytes` and stored in the manifest.
2. It also checks the migration marker and warns (but does not abort) on a mismatch.
3. Checksum validation (lines 61–77): for every `entry_name, expected_hash` in `manifest["checksums"]`, it verifies the entry exists in the archive (warning if missing), then computes `sha256_of_bytes(zf.read(entry_name))` — a plain `hashlib.sha256(...).hexdigest()` from `core/services/restore/helpers.py` — and compares it to the expected hash.
4. If any mismatch is found, it prints `FAIL Checksum FAILED for <entry>` and raises `CommandError("Backup archive is corrupted (checksum mismatch). Restore aborted.")`, so no data is restored. If all pass, it prints `OK All checksums valid` and proceeds to sort the table files (`NN_<name>.json`, with optional letter suffix like `16b_`) into restore order.

So validation is a full-archive SHA-256 comparison against the manifest, performed before any row is deserialized, with a hard abort on corruption.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 15702, out 512
