# invoices

Prose is explanatory. The following contract is authoritative.

```dpr-playbook
{
  "schema": 1,
  "id": "invoices",
  "steps": [
    "S01",
    "S02",
    "S03",
    "S04",
    "S05",
    "S06"
  ]
}
```

## S01 files.snapshot@1

```dpr-step
{
  "id": "S01",
  "action": "files.snapshot@1",
  "args": {
    "snapshot": "input.snapshot.csv",
    "digest": "input.sha256"
  }
}
```

## S02 csv.validate@1

```dpr-step
{
  "id": "S02",
  "action": "csv.validate@1",
  "args": {
    "source": "input.snapshot.csv",
    "columns": [
      "id",
      "status",
      "amount_cents"
    ],
    "key": "id",
    "enums": {
      "status": [
        "paid",
        "void"
      ]
    },
    "integers": [
      "amount_cents"
    ],
    "nonempty": [
      "id"
    ]
  }
}
```

## S03 csv.select@1

```dpr-step
{
  "id": "S03",
  "action": "csv.select@1",
  "args": {
    "source": "input.snapshot.csv",
    "target": "normalized.csv",
    "key": "id",
    "where": {
      "status": "paid"
    }
  }
}
```

## S04 csv.aggregate@1

```dpr-step
{
  "id": "S04",
  "action": "csv.aggregate@1",
  "args": {
    "source": "normalized.csv",
    "target": "totals.json",
    "field": "amount_cents",
    "sum_key": "total_cents"
  }
}
```

## S05 json.threshold@1

```dpr-step
{
  "id": "S05",
  "action": "json.threshold@1",
  "args": {
    "source": "totals.json",
    "target": "decision.json",
    "field": "total_cents",
    "threshold": 3000,
    "review": "review_required.json"
  }
}
```

## S06 files.report@1

```dpr-step
{
  "id": "S06",
  "action": "files.report@1",
  "args": {
    "target": "report.json",
    "decision": "decision.json"
  }
}
```

