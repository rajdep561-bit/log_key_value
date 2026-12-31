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
    S["set(key, value)"] -->|add one line to the end| L[("log file on disk")]
    S -->|save where the line starts| I["index in memory"]
    G["get(key)"] -->|look up the position| I
    G -->|jump there and read one line| L
    L -.->|read once at startup to rebuild| I
```

Each write becomes one line of JSON. Changing a value adds a new line and leaves the old one in place, so the newest line for a key is its current value:

```
{"key": "city", "value": "Paris"}
{"key": "name", "value": "Ada"}
{"key": "city", "value": "Rome"}
```

The index is a Python dictionary that holds the byte where each key's newest line starts. For the log above it is:

```python
{"city": 66, "name": 34}
```

So `get("city")` jumps to byte 66, reads one line and returns `"Rome"`. The index is only in memory, so it is rebuilt from the log each time the database is opened.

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

The tests check that:

- the newest value wins, and missing keys return `None`
- old lines are never changed, and data survives reopening the file
- values can contain new lines and quotes
- the index holds the right positions, and is rebuilt when the file is reopened
- `get` jumps to its line without reading the lines before it

## Design decisions and trade-offs

| Decision | Why | Cost |
|---|---|---|
| Add to the end of the log instead of editing values in place | Writes are simple and never overwrite old data | The file keeps growing |
| Store records as lines of JSON | Easy to read and debug, and handles quotes and new lines safely | Larger and slower to read than a binary format |
| Keep a hash index in memory | `get` reads one line however long the log is | Every key must fit in memory |
| Rebuild the index by reading the log at startup | The log is the only file to keep correct | Opening a large log takes longer |

### Cost of each operation

| Operation | Without the index | With the index |
|---|---|---|
| `get` | O(n) | O(1) on average |
| `set` | O(1) | O(1) on average |
| Open | O(1) | O(n) |

Here n is the number of lines in the log.

## Current limits

- All keys must fit in memory. Values stay on disk.
- Old values are never removed, so the file keeps growing and takes longer to open.
- If a crash leaves a half-written last line, the database fails to open.
- It is made for one program at a time and has no locking.

## Roadmap

- [x] `set` and `get` on an append-only log
- [x] Hash index from each key to its position in the file, so `get` can jump straight to it
- [ ] Compaction to remove old values
- [ ] Stretch goal: an LSM-tree

## The concept behind it

This project follows the storage and retrieval chapter of *Designing Data-Intensive Applications* by Martin Kleppmann, which starts from a simple log and adds an index and compaction to it. The book describes the same in-memory hash index in Bitcask, a storage engine for the Riak database.

## License

[GPL-3.0](LICENSE)
