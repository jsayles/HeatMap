# 02-validation-portrait-mapping.md

## 1) Executive Summary

- **Overall:** **PASS.** No gates tripped. There are no CRITICAL or HIGH issues; 2 MEDIUM and 4 LOW issues are listed in section 3.
- **Implementation Ready:** **Yes.** Every functional requirement in spec 02 is implemented and backed by passing tests plus live checks. The deviations from the plan were deliberate, approved by Jacob, and documented in the proofs.
- **Key metrics:**
  - Functional requirements verified: **28 / 28 (100%)**.
  - Proof artifacts working: **24 / 25 (96%)**. The one exception is the private-photo comparison (sub-task 3.7), which was deliberately skipped.
  - Files changed vs expected: all 33 core and supporting files in the task list's Relevant Files table exist and were changed. Changed files that weren't listed are all linked: migrations, `realign_portraits.py`, `apps.py`, `__init__` files, the deleted `heatmap/views.py`, proof images, and the spec 01 close-out docs.

**Gate results**

| Gate | Result | Notes |
| --- | --- | --- |
| A: no CRITICAL/HIGH | PASS | 2 MEDIUM, 4 LOW |
| B: no `Unknown` requirements | PASS | 28/28 Verified |
| C: proof artifacts accessible and working | PASS | All 6 proof docs and 6 screenshots exist. Tests and CLI checks re-run green. 3.7 is documented as skipped. |
| D: file integrity | PASS | D1: every core change maps to a task. D2: supporting files are linked by commit messages and proof docs. |
| E: repository standards | PASS | Standard Django, uv, pytest, ruff; commits on `main` |
| F: no credentials in proofs | PASS | The scan found only mentions of the launch secret and passwordless login, no secrets. No private subject's name appears anywhere in the repo. |

## 2) Coverage Matrix

### Functional Requirements

| Requirement | Status | Evidence |
| --- | --- | --- |
| **U1-1** PostgreSQL + PostGIS is the only database (GeoDjango) | Verified | `heatmap/settings.py` uses the PostGIS engine; live `postgis_full_version()` reports 3.6.2; commit `a7367e1` |
| **U1-2** Subject (name, notes, intake) separate from `User`; files use the ID only | Verified | `tests/test_subjects.py` (no `User` relation, `subject_<id>`, intake rules); commits `a7367e1`, `0e285f0` |
| **U1-2a** Gender with no "Other", "In my own words", pronouns, year of birth (adults) | Verified | `tests/test_subjects.py::test_gender_has_no_other_option`, `…self_described…`, `…year_of_birth…` |
| **U1-3** Portrait belongs to a subject, view type "front", one per view | Verified | `tests/test_coverage.py::test_second_front_portrait_is_refused` (form and database constraint) |
| **U1-4** Subjects edited in admin; import screen inside the app window | Verified | `tests/test_subjects.py::test_admin_*`; screenshot `02-task-02-import.png` |
| **U1-5** Accepts JPEG, PNG and HEIC | Verified | `tests/test_import.py::test_heic_is_stored_as_jpeg`, `test_png_is_stored_as_png`, `test_non_photo_is_refused` |
| **U1-6** Rotation applied, GPS/XMP location removed, camera details kept | Verified | `tests/test_import.py::test_location_removed_and_camera_details_kept`, `test_photo_is_rotated_upright`; live check: 13 stored originals, 0 with GPS or XMP |
| **U1-7** Stored under `MEDIA_ROOT` = `recordings/` at an ID-only path; the original isn't kept elsewhere | Verified | `tests/test_import.py::test_import_stores_cleaned_jpeg_under_id_only_path`, `test_no_copy_left_in_temp_upload_folder`; `git check-ignore recordings/subject_1` |
| **U1-8** Coverage for chest, sex (`genitals`) and buttocks: exposed / covered / not in photo | Verified | `tests/test_coverage.py::test_coverage_labels`, `test_import_refuses_unset_coverage` |
| **U1-9** Overall level worked out from coverage | Verified | `tests/test_coverage.py::test_level_is_worked_out_from_coverage` (8 cases) |
| **U2-1** Comparison tool runs 3 methods and writes side-by-side sheets with run times | Verified | `tests/test_compare_command.py`; CLI run on 10 fixtures in `02-task-03-proofs.md`; `02-task-03-comparison.png` |
| **U2-2** Comparison output only in a private, git-ignored place | Verified | `test_writes_one_numbered_sheet_per_photo_inside_media_root`, `test_sheet_names_never_include_the_photo_name` |
| **U2-3** Artist picks the winner; decision recorded without images | Verified (fixtures only) | `docs/decisions/0001-background-removal.md`; private-photo run skipped, see issue M2 |
| **U2-4** One setting names the method; common interface | Verified | `SEGMENTATION_METHOD` in settings; `METHODS` dict in `body_map/segmentation.py`; `test_segment_uses_the_configured_method` |
| **U2-5** Import runs the method and saves the cutout and mask | Verified | `tests/test_import_pipeline.py::test_import_stores_cutout_mask_and_outline`; real import in `02-task-04-proofs.md` |
| **U2-6** Largest region traced, smoothed, valid, stored in PostGIS (photo coordinates) | Verified | `tests/test_outline.py` (5 tests, including the self-touching repair); live: 11 of 11 outlines valid |
| **U2-7** No usable outline means rejected with a reason, keeping nothing | Verified | `test_photo_with_no_person_is_rejected_and_leaves_nothing`, `test_failure_while_saving_removes_the_folder`, `test_import_view_shows_no_person_reason` |
| **U3-1** Key points detected: nose bridge, eyes, shoulders, plus others | Verified | `tests/test_landmarks_pipeline.py::test_mediapipe_finds_nose_bridge_and_shoulders_on_fixtures` (10/10); 34 points per real portrait |
| **U3-2** Key points stored as named PostGIS points in both coordinate systems | Verified | `test_aligned_portrait_stores_points_outline_and_image` |
| **U3-3** Alignment: nose bridge fixed, shoulder width sets scale, ~~shoulder line levels rotation~~ **no rotation** (changed, approved) | Verified | `tests/test_alignment.py` (nose within 0.5, width within 0.5%, `test_photo_is_not_rotated`); live: 11 nose bridges at (500, 200), no rotation |
| **U3-4** Alignment numbers stored; either coordinate system can be rebuilt | Verified | `test_round_trip_grid_to_px_and_back`; `realign_portraits` tests |
| **U3-5** Grid outline and aligned image stored | Verified | `test_aligned_portrait_stores_points_outline_and_image` |
| **U3-6** Upper-body-only photos align | Verified | `test_upper_body_only_points_align`; Demo 05, 06 and 07 aligned live |
| **U3-7** Missing nose bridge or shoulder means kept as "not aligned" with the reason | Verified | `test_no_face_keeps_portrait_as_not_aligned`, `test_one_missing_shoulder_is_named` |
| **U3-8** Portrait view: photo with outline and points, aligned cutout with marks, coverage, level, status | Verified | `tests/test_views.py::test_portrait_view_*`, `test_not_aligned_portrait_*`; screenshots `02-task-06-portrait-view*.png` |
| **U3-9** Overlay of all aligned outlines, no photos | Verified | `test_overlay_draws_one_outline_per_aligned_portrait_and_no_photos`; `02-task-06-overlay.png` |
| **U3-10** Spatial questions across subjects | Verified | Live `ST_Contains` query: 11 of 11 aligned portraits contain (500, 300) |
| **U3-11** Room for body areas later (by-name points, more than one shape per portrait) | Verified | `Keypoint` stored by name; Open Questions 5 and 6 in the spec |

### Repository Standards

| Standard Area | Status | Evidence & Compliance Notes |
| --- | --- | --- |
| Standard Django (startapp, admin, media handling, settings) | Verified | One `body_map` app; `MEDIA_ROOT`; `SECRET_KEY` in `settings.py` (see L3) |
| Minimal MVP (one app, flat modules, no registries) | Verified | Flat `segmentation.py`, `landmarks.py`, `pipeline.py`; `METHODS` is a plain dict |
| uv / Python 3.15 / Django 6.1 | Verified | `pyproject.toml`, `uv.lock` |
| Testing (pytest-django, deterministic fakes) | Verified | 92 pass; fakes via `monkeypatch` (`fake_segment`, `fake_landmarks`); real-model fixture tests fail rather than skip (audit flag 1 resolved) |
| Quality gates (ruff check/format, migrations) | Verified | `All checks passed!`, `62 files already formatted`, `No changes detected` |
| Workflow (conventional commits on `main`, task references) | Verified | 7 commits, each `feat:` or `docs:` with "Related to T<n>.0 in Spec 02" |
| Privacy (no private images or names in the public repo) | Verified | No private subject's name in the repo; only openly licensed fixtures and derived images committed, with credits |

### Proof Artifacts

| Unit/Task | Proof Artifact | Status | Verification Result |
| --- | --- | --- | --- |
| T1.0 | CLI: `postgis_full_version()`, `showmigrations` | Verified | PostGIS 3.6.2; `body_map` 0001–0004 applied |
| T1.0 | Test: full suite on PostGIS + `test_subjects.py` | Verified | 92 passed |
| T2.0 | Test: `test_import.py` | Verified | 9 passed |
| T2.0 | Test: `test_coverage.py` | Verified | 11 passed |
| T2.0 | Screenshot: `02-task-02-import.png` | Verified | Exists, embedded in the proof doc; shows the import screen with Demo Image 01 |
| T3.0 | CLI: `compare_segmentation` on a folder | Verified | 10 fixtures, 3 methods, run times listed |
| T3.0 | Document: `docs/decisions/0001-background-removal.md` | Verified (fixtures only) | Exists; records choice, evidence, open items |
| T3.0 | Screenshot: `02-task-03-comparison.png` | Verified | Exists, embedded; openly licensed fixture with credit |
| T3.0 | Test: `test_segmentation.py`, `test_compare_command.py` | Verified | 6 passed |
| T3.0 | Run on at least 5 private photos (sub-task 3.7) | Not done (accepted) | Skipped by Jacob; recorded in the decision record, task list and proof (see M2) |
| T4.0 | Test: `test_outline.py`, `test_import_pipeline.py` | Verified | 9 passed |
| T4.0 | CLI: `psql` outline validity | Verified | 11 valid of 11 outlines |
| T5.0 | Test: `test_alignment.py`, `test_landmarks_pipeline.py` | Verified | All pass (including no-rotation and realign tests) |
| T5.0 | Test: real MediaPipe on fixtures | Verified | 10/10 find nose bridge and shoulders |
| T5.0 | CLI: `psql` nose bridge at (500, 200) | Verified | 11 nose bridges at (500, 200): true |
| T5.0 | Image: `02-task-05-aligned.png` | Verified (superseded) | Shows the earlier rotated, 2000-tall grid; the proof doc says rotation was later removed and the task 6.0 screenshots show the final look |
| T6.0 | Screenshots: `02-task-06-portrait-view.png`, `…-02.png`, `02-task-06-overlay.png` | Verified | Exist and are embedded; show final alignment and an outlines-only overlay |
| T6.0 | Test: `test_views.py` | Verified | 5 passed |
| T6.0 | CLI: `ST_Contains` spatial query | Verified | 11 of 11 aligned portraits contain (500, 300) |

## 3) Validation Issues

| Severity | Issue | Impact | Recommendation |
| --- | --- | --- | --- |
| MEDIUM | **M1. Deleting a portrait leaves its photo files on disk.** Django doesn't delete files when a model row is deleted, and nothing in `body_map` does it either. Evidence: `recordings/subject_1/portrait_1/original.jpg` exists with no matching portrait in the database; it's an earlier import of a real subject, deleted in the admin before re-importing. Spec 02 has no deletion requirement, but it conflicts with the project's "you can watch me delete it" promise. | Privacy: deleted photos persist on disk and in backups | In the next spec, delete a portrait's whole folder when the portrait or subject is deleted (a `post_delete` handler or an explicit delete action), with a test. Now: remove the orphaned folder by hand (Jacob's call, since it holds a real subject's photo). |
| MEDIUM | **M2. Background removal judged on fixtures only.** Success Metric 1 (at least 5 real portraits) and sub-task 3.7 were not met. Evidence: decision record, "Open"; task list 3.7 marked skipped. | The chosen method is unproven on real phone photos | Run `compare_segmentation` on real portraits kept in a folder inside `recordings/` before relying on it for real sessions, and update the decision record. |
| LOW | **L1. A legacy portrait has no outline or alignment.** TestM's portrait (`subject_2/portrait_2`) was imported before outlines and alignment existed. Dev data only. | The portrait view shows "Not processed"; it's excluded from the overlay | Delete and re-import, or add re-processing in the editing spec. |
| LOW | **L2. The task 5.0 proof image shows the superseded alignment.** `02-task-05-aligned.png` shows the earlier rotated 1000 × 2000 grid. | A reviewer could misread the final behavior | Already explained in `02-task-06-proofs.md`; optionally add a note under the image in `02-task-05-proofs.md`. |
| LOW | **L3. The Django `SECRET_KEY` is committed** in `heatmap/settings.py` (the `django-insecure-` default). Jacob chose this to stay standard; the app is local-only and protected by the launch secret. | Low; sessions and CSRF are signed with a public key | Acceptable for now; move it to an environment variable if the app is ever reachable beyond localhost. |
| LOW | **L4. A noisy warning in the terminal.** "StreamingHttpResponse must consume synchronous iterators" appears when Django serves static and media files under uvicorn. | Cosmetic only | Optional: serve files async-natively later (for example with WhiteNoise). |

## 4) Evidence Appendix

### Commits analyzed (spec 02)

| Commit | Task | Summary |
| --- | --- | --- |
| `fa3c6ed` | Planning | Closed spec 01; spec 02 spec, questions and audit; openly licensed fixtures with attribution |
| `a7367e1` | T1.0 | PostGIS database; `body_map` app; `Subject`; README |
| `0e285f0` | T2.0 | Import screen; location removal; coverage; subject intake |
| `8d4dc53` | T3.0 | Segmentation methods; `fetch_models`; `compare_segmentation`; decision record |
| `9fb89b3` | T4.0 | Cutout, mask, outline in PostGIS; all-or-nothing pipeline; `IMAGE_SRID` |
| `f4ccc92` | T5.0 | MediaPipe key points; alignment; `Keypoint` |
| `d3e9c89` | T6.0 | Portrait view; overlay; no rotation; 1000 × 1600 grid; `realign_portraits`; outline repair fix |

### Changed files outside the Relevant Files table (all linked)

| File | Type | Linkage |
| --- | --- | --- |
| `body_map/migrations/0001`–`0004` | Core (schema) | Generated by the model changes in T1.0, T2.0, T4.0 and T5.0 |
| `body_map/management/commands/realign_portraits.py` | Core | T6.0 review change; commit `d3e9c89`; `02-task-06-proofs.md` |
| `body_map/apps.py`, `__init__.py` files | Core (scaffold) | Created by `startapp` in T1.0 |
| `heatmap/views.py` (deleted) | Core | T2.0 replaced the placeholder home view (sub-task 2.6) |
| `tests/conftest.py`, `tests/test_access.py` | Supporting | Test settings and fakes for T2.0–T5.0; `django_db` mark because `/` now reads the database |
| `docs/specs/01-…` | Supporting | Spec 01 close-out (commit `fa3c6ed`) |
| `docs/specs/02-…/02-proofs/*.png` | Supporting | Embedded in their task proof docs |

### Commands executed

~~~text
$ uv run pytest -q                          → 92 passed in 6.81s
$ uv run ruff check .                       → All checks passed!
$ uv run ruff format --check .              → 62 files already formatted
$ uv run manage.py makemigrations --check   → No changes detected
$ uv run manage.py check                    → System check identified no issues (0 silenced).
$ psql … postgis_full_version()             → POSTGIS="3.6.2
$ uv run manage.py showmigrations body_map  → [X] 0001 … [X] 0004
$ psql … ST_IsValid(outline_px)             → 11 valid of 11 outlines
$ psql … nose_bridge point_grid             → 11 nose bridges at (500,200): true
$ psql … align_rotation_deg <> 0            → rotation applied anywhere: false
$ psql … ST_Contains(outline_grid, (500,300)) → 11
$ GPS/XMP scan of recordings/*/original.*   → 13 stored originals, 0 with GPS or XMP
$ git check-ignore recordings/subject_1 body_map/ml_models db.sqlite3 → all ignored
$ credential scan of docs/specs/02-…, docs/decisions, README → no secrets (only mentions of the launch secret and passwordless login)
$ private-name scan of the repo             → none
~~~

---

**Validation Completed:** 2026-10-25
**Validation Performed By:** Claude Opus 5.5 (claude-opus-5-5)
