# Timeline VCS prototype

Semantic diff and three-way merge for a video timeline stored as JSON.

- Clips have stable IDs; media is referenced by content hash, so history never copies footage.
- `diff` reports changes in editor terms (trimmed, moved, regraded), not text lines.
- `merge` combines non-overlapping edits automatically; only same-clip, same-property collisions become conflicts.

```
python3 vc.py diff base.json alice.json
python3 vc.py merge base.json alice.json bob.json
python3 vc.py merge base.json alice.json bob.json --take theirs
```

Demo: Alice and Bob branch from `base.json`. Both regrade `intro` and trim `interview` differently (2 conflicts). Alice's music trim and B-roll move, and Bob's new title clip and track move, merge cleanly.
