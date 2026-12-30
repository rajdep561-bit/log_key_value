# log_key_value

![Python 3](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)
![Topic: storage engines](https://img.shields.io/badge/topic-storage%20engines-orange)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)

A small key-value store in Python that saves every write to an append-only log file. I'm building it step by step to learn how databases store and find data.

It uses only the Python standard library.

## How it works

```mermaid
flowchart LR
    S["set(key, value)"] -->|add one line to the end| L[("log file")]
    L -->|read every line, keep the newest match| G["get(key)"]
```

Each write becomes one line of JSON. Changing a value adds a new line and leaves the old one in place, so the newest line for a key is its current value:

```
{"key": "city", "value": "Paris"}
{"key": "name", "value": "Ada"}
{"key": "city", "value": "Rome"}
```

Here `get("city")` returns `"Rome"`.

## Try it

```python
from log_key_value import LogKV

db = LogKV("demo.log")
db.set("city", "Paris")
db.set("city", "Rome")

print(db.get("city"))     # Rome
print(db.get("country"))  # None
```

The data is still there when you open the same file again.

## Run the tests

There is nothing to install.

```bash
git clone https://github.com/rajdep561-bit/log_key_value.git
cd log_key_value
python3 -m unittest -v
```

The tests check that the newest value wins, old lines are never changed, data survives reopening the file, missing keys return `None`, and values can contain new lines and quotes.

## Design decisions and trade-offs

| Decision | Why | Cost |
|---|---|---|
| Add to the end of the log instead of editing values in place | Writes are simple and never overwrite old data | The file keeps growing |
| Store records as lines of JSON | Easy to read and debug, and handles quotes and new lines safely | Larger and slower to read than a binary format |
| Read the whole log on every `get` | The simplest correct version to start from | Reads slow down as the log grows |

## Current limits

- `get` takes longer as the log grows, because it reads every line.
- Old values are never removed, so the file only gets bigger.
- If a crash leaves a half-written last line, `get` fails when it reaches it.
- It is made for one program at a time and has no locking.

## Roadmap

- [x] `set` and `get` on an append-only log
- [ ] Hash index from each key to its position in the file, so `get` can jump straight to it
- [ ] Compaction to remove old values
- [ ] Stretch goal: an LSM-tree

## The concept behind it

This project follows the storage and retrieval chapter of *Designing Data-Intensive Applications* by Martin Kleppmann, which starts from a simple log and adds an index and compaction to it.

## License

[GPL-3.0](LICENSE)
