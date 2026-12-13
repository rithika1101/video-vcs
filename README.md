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

## Example output

```
$ python3 vc.py merge base.json alice.json bob.json

ours changes:
  broll: moved on timeline 36.0s -> 32.0s
  interview: trimmed end by 6.0s
  intro: grade changed neutral -> warm
  music: trimmed end by 4.0s
theirs changes:
  broll: moved from track V1 to V2
  interview: trimmed end by 10.0s
  intro: grade changed neutral -> cool
  title: added on track V2 at 2.0s

conflicts: 2
  interview.src_out: base=40.0 ours=34.0 theirs=30.0
  intro.grade: base=neutral ours=warm theirs=cool

wrote merged.json
```

Alice's B-roll move and Bob's track change combine automatically, so the B-roll ends up on V2 at 32s. Only the two edits that touch the same clip property are conflicts.
