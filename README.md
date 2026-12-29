# cloud-cost-guardrails

An offline CLI that reads a cloud cost/inventory export (CSV or JSON) and
flags the usual waste: idle instances, oversized instances, unattached
volumes, and untagged resources — with a rough monthly savings estimate
for each finding.

No cloud API calls, no credentials. You export, it analyses. That makes it
safe to run anywhere and easy to test.

## Input format

CSV or JSON list of resources with these fields (extra fields ignored):

| Field | Meaning |
|---|---|
| `id` | resource identifier |
| `type` | `instance`, `volume`, `load_balancer`, ... |
| `monthly_cost` | current monthly cost in USD |
| `cpu_p95` | 95th-percentile CPU % over the window (instances) |
| `attached` | `true`/`false` (volumes) |
| `tags` | `key=value;key=value` in CSV, object in JSON |

## Rules

- **Idle instance** — `cpu_p95 < 5`: recommend stop/terminate, save 100%.
- **Oversized instance** — `cpu_p95 < 20`: recommend one size down, save ~50%.
- **Unattached volume** — `attached = false`: recommend snapshot + delete, save 100%.
- **Untagged resource** — missing `owner` or `env` tag: flag for ownership
  (no savings claimed; you cannot optimise what nobody owns).

Thresholds are flags, not constants: `--idle-cpu`, `--oversized-cpu`.

## Run it

```bash
python3 -m cost_guardrails sample-data/resources.csv
python3 -m cost_guardrails sample-data/resources.json --format json
python3 -m unittest discover -s tests -p 'test_*.py'
```

Exit code is `1` when estimated monthly savings exceed
`--fail-over` (default: never), so CI can gate on waste creeping back.

Personal portfolio project. Estimates are deliberately rough — the point is
a short, ranked list a human can act on, not a billing system.
