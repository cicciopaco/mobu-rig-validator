# User stories: work-scene validator

The validator checks an animator's MotionBuilder work scene against the project
requirements. It only reports; it never changes the scene.

Each story below says who needs something and why, and lists acceptance criteria
that can be answered with pass or fail. Each story is implemented by one check,
and its criteria are covered by unit tests and by real scenes.

| Story | Check | Code | Tests | Config key |
|-------|-------|------|-------|------------|
| S1 Frame rate | C1 | `check_frame_rate` | `tests/test_frame_rate.py` | `expected_fps` |
| S2 Character mesh group | C2 | `check_mesh_group` | `tests/test_mesh_group.py` | `mesh_group_name` |
| S3 Take names | C3 | `check_take_names` | `tests/test_take_names.py` | none |

All checks live in `core/workscene_checks.py`. Scene reading lives in
`mobu_adapter/workscene_adapter.py`. Expected values live in `config/workscene.json`.

---

## S1 - Frame rate

**Story:** As an animator, I want my MotionBuilder work scene to be set to 30 fps,
so that it matches the project specifications.

**Acceptance:**
- The scene frame rate equals the expected rate (30 fps).
- 29.97 fps is not valid. The tolerance is 0.001 fps.
- A failure names both the actual and the expected rate.

**Ground truth:** real scenes at 30 fps (pass), 24 fps and 72 fps (fail).

**Priority:** must

---

## S2 - Character mesh group

**Story:** As an animator, I want every mesh bound to the skeleton of my work
scene to be in one group named `character mesh`, which is shown, not pickable
and not transformable, so that *(add your reason here: it was not in the
original story)*.

**Acceptance:**
- All meshes bound to the skeleton are members of the group named exactly
  `character mesh` (case-sensitive; the name comes from the config).
- Exactly one group has that name. A different case (`Character Mesh`) fails.
- The group is visible, not pickable, not transformable.
- A bound mesh must belong to that group and to no other group.
- The check places no requirement on models that are not bound meshes, whether
  they are in the group or elsewhere.
- A scene with no bound meshes needs no group.
- "Bound mesh" means a model whose `SkeletonDeformable` flag is on.
- A failure names the missing meshes, the bound meshes that are also in other
  groups (with those groups), and the wrong flags.

**Ground truth:** the oracle scene (pass); a scene whose group is pickable (fail);
a scene with only unbound meshes (pass, no group required). Not yet run in
MotionBuilder: the scene whose group is empty with both meshes outside it, and
a scene in which a bound mesh is also in a second group (to be built).

**Priority:** must

---

## S3 - Take names

**Story:** As an animator, I want every take in my work scene to have no blank
spaces in its name, so that the exported animation name matches the project's
requirement.

**Acceptance:**
- No take name contains whitespace (space, tab, line break, non-breaking space).
- `Take 001`, MotionBuilder's default name, fails.
- A failure lists every offending take, in alphabetical order.
- MotionBuilder does not allow empty take names, so no rule is needed for them.

**Ground truth:** scenes with clean names (pass); a scene with `Take 002` and
`jump high` (fail).

**Priority:** must

---

## Decisions

- Check-only for now. Fixes would be a separate step, because a fix changes the scene.
- Expected values live in `config/workscene.json`, not in the code. Unknown keys
  in the config are rejected, so a typo cannot pass silently.
- The group name is `character mesh` in lower case. An earlier draft used
  `Character Mesh`; that was dropped.
- The frame rate must be exactly the expected value (within 0.001).
- A bound mesh may be in only one group. Changed after the first version, which
  allowed meshes to be in other groups as well.
- Checks are plain functions on plain data, so they run and are tested without MotionBuilder.

## Out of scope for now

- Fixing problems automatically.
- The Mixamo rig setup tool. `SPEC_setup.md` and its review notes are kept; the
  work is parked.
- A JSON exporter for whole scenes.

---

## Template for a new story

```
## S<n> - <short name>

**Story:** As a <role>, I want <something>, so that <outcome that matters>.

**Acceptance:**
- <a condition that can be answered with pass or fail>
- <another>

**Ground truth:** <scenes or data that show pass and fail; kept local if they contain project assets>

**Priority:** must / should / nice
```

## How a story becomes a check

1. Write the story and its acceptance criteria here.
2. Review the criteria for gaps and anything that cannot be tested. Settle the open points.
3. Note which data the check needs. If an API is unfamiliar, run a read-only probe first.
4. Write the tests, then the check, then the adapter function that reads the data.
5. Run it on real scenes, one that passes and one that fails, and log the failures and the time.
