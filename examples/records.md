# Active inventory records

Synthetic input. The reviewed key is record_id, not group_id. See
[expected results and limits](../docs/records-example.md).

```dpr-playbook
{
  "schema": 1,
  "id": "active-records",
  "steps": [
    "R01",
    "R02",
    "R03",
    "R04",
    "R05"
  ]
}
```

## R01 Snapshot input

```dpr-step
{
  "id": "R01",
  "action": "files.snapshot@1",
  "args": {
    "snapshot": "records.snapshot.csv",
    "digest": "records.sha256"
  }
}
```

## R02 Validate records, not groups

```dpr-step
{
  "id": "R02",
  "action": "csv.validate@1",
  "args": {
    "source": "records.snapshot.csv",
    "columns": [
      "record_id",
      "group_id",
      "status",
      "units"
    ],
    "key": "record_id",
    "enums": {
      "status": [
        "active",
        "inactive"
      ]
    },
    "integers": [
      "units"
    ],
    "nonempty": [
      "record_id",
      "group_id"
    ]
  }
}
```

## R03 Keep active records

```dpr-step
{
  "id": "R03",
  "action": "csv.select@1",
  "args": {
    "source": "records.snapshot.csv",
    "target": "active.csv",
    "key": "record_id",
    "where": {
      "status": "active"
    }
  }
}
```

## R04 Sum units

```dpr-step
{
  "id": "R04",
  "action": "csv.aggregate@1",
  "args": {
    "source": "active.csv",
    "target": "totals.json",
    "field": "units",
    "sum_key": "total_units"
  }
}
```

## R05 Inventory artifact hashes

```dpr-step
{
  "id": "R05",
  "action": "files.report@1",
  "args": {
    "target": "report.json"
  }
}
```
