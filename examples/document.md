# document

Prose is explanatory. The following contract is authoritative.

```dpr-playbook
{
  "schema": 1,
  "id": "document",
  "steps": [
    "D01",
    "D02",
    "D03",
    "D04"
  ]
}
```

## D01 files.snapshot@1

```dpr-step
{
  "id": "D01",
  "action": "files.snapshot@1",
  "args": {
    "snapshot": "document.snapshot.txt",
    "digest": "document.sha256"
  }
}
```

## D02 files.digest@1

```dpr-step
{
  "id": "D02",
  "action": "files.digest@1",
  "args": {
    "source": "document.snapshot.txt",
    "target": "digest.json"
  }
}
```

## D03 json.emit@1

```dpr-step
{
  "id": "D03",
  "action": "json.emit@1",
  "args": {
    "target": "notice.json",
    "value": {
      "reason": "document has at least four bytes"
    }
  },
  "when": {
    "file": "digest.json",
    "field": "bytes",
    "op": "gte",
    "value": 4
  }
}
```

## D04 files.report@1

```dpr-step
{
  "id": "D04",
  "action": "files.report@1",
  "args": {
    "target": "bundle.json"
  }
}
```

