Goal: export the state of a MotionBuilder scene to JSON, so it can be compared against a scripted result (the "golden file" idea) and reused by the validator.

Input: the currently open scene. Output: one JSON file per scene, written into private/.

Rules: read-only (the script must never modify the scene), deterministic (the same scene gives the same JSON), and normalized (rounded floats, no object IDs, sorted lists).

Out of scope: mesh geometry, skin weights, materials.


