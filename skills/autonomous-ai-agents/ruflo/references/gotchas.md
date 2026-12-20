# `memory search` in an uninitialized dir (captured)

```
$ cd /some/empty/dir && ruflo memory search -q "anything"
[INFO] Searching: "anything" (semantic)
[ERROR] Database not found
$ echo $?
0
```

Notes:
- Exit code is **0** even on this error — parse the text, not the status.
- Nothing was created in the directory; the store lives at `<cwd>/.swarm/memory.db` and only exists
  after `ruflo memory init` (or a full `ruflo init`).
- Memory is **per project directory**, not global: the same query in another repo sees a different store.
  `ruflo memory peek` always prints the resolved root and row counts — use it when recall looks empty.
