# Working with AI on this repo

## Rules
1. Spec first. The AI gets the spec file, not a vague request.
2. Before writing code, the AI reviews the spec and lists ambiguities and contradictions. No code until those are resolved
3. Tests before code where the logic can run in plain Python.
4. One logical change per commit, small diffs.
5. Run everything. Never accept code that hasn't been run.
6. Verify every PYFBSDK call against the 2026 docs or a runtime listing.
7. The AI must say when it is unsure an API exists, and must not invent names.
8. Scripts that read scenes are read-only unless the spec says otherwise.
9. Nothing from private/ is committed. Check `git status` before every commit.
10. Log every failure the moment it happens.

## Failure log
One row per failure.

| Date       | Task | What the AI produced                                    | What was wrong | Fix | Time lost (hh:mm) |
|------------|------|---------------------------------------------------------|----------------|-----|-------------------|
| 2026-12-16 | Setup script | Code for steps 0-2 from an unreviewed spec              | Process failure: no spec review first; several ambiguities surfaced only afterwards | Added rule 2 to WORKFLOW.md | 01:00             |
| 2026-12-17 | Rig setup analysis | Said Mixamo characters normally arrive in a T-pose and suggested only checking the pose | Wrong assumption: the before/after scan showed a bent pose that has to be corrected | Read the scan data instead of assuming | 02:00             |
| 2026-12-19 | C2 adapter | Assumed every flag is a property object read with .Data | Wrong assumption: SkeletonDeformable returned a plain bool in the real scene; the fake test scene shared my assumption | Added a helper that accepts both shapes, with tests; probe output did not show the value type | 00:15             |

What was wrong: hallucinated method / outdated API / wrong convention /
wrong assumption / other.

## Timing log
| Task                                                              | My estimate by hand (hh:mm) | Actual time with AI (hh:mm) | Review cycles | Notes                                                            |
|-------------------------------------------------------------------|-----------------------------|-----------------------------|---------------|------------------------------------------------------------------|
| C3 take-name check (tests, code, adapter, runner)                 | 06:00                       | 02:00                       | 0             | Worked first run in MotionBuilder; tests written before the code |
| C1 frame-rate check and config file                               | 06:00                       | 01:30                       | 1             | Worked first run in MotionBuilder; tests written before the code |
| C2 Bound meshes group containment                                 | 04:00                       | 01:30                       | 1             | Worked second run in MotionBuilder; tests written before the code|
| C2 Bound changed C2 specific: bound mesh can be only in one group | 02:00                       | 00:30                       | 1             | Worked second run in MotionBuilder; tests written before the code|

