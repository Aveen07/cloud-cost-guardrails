"""Waste-detection rules. Pure functions over resource dicts."""
from dataclasses import dataclass


@dataclass
class Finding:
    resource_id: str
    rule: str
    detail: str
    monthly_savings: float


def _tags(resource):
    tags = resource.get("tags") or {}
    if isinstance(tags, str):
        parsed = {}
        for pair in tags.split(";"):
            if "=" in pair:
                key, value = pair.split("=", 1)
                parsed[key.strip()] = value.strip()
        return parsed
    return tags


def _truthy(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "yes", "1"}


def evaluate(resource, idle_cpu=5.0, oversized_cpu=20.0):
    """Return findings for one resource dict."""
    findings = []
    rid = str(resource.get("id", "<unknown>"))
    rtype = str(resource.get("type", "")).lower()
    cost = float(resource.get("monthly_cost") or 0)
    cpu = resource.get("cpu_p95")
    cpu = float(cpu) if cpu not in (None, "") else None

    if rtype == "instance" and cpu is not None:
        if cpu < idle_cpu:
            findings.append(Finding(rid, "idle-instance",
                f"p95 CPU {cpu:.1f}% is below idle threshold {idle_cpu}%; stop or terminate",
                round(cost, 2)))
        elif cpu < oversized_cpu:
            findings.append(Finding(rid, "oversized-instance",
                f"p95 CPU {cpu:.1f}% is below {oversized_cpu}%; consider one size down",
                round(cost * 0.5, 2)))
    if rtype == "volume" and not _truthy(resource.get("attached", True)):
        findings.append(Finding(rid, "unattached-volume",
            "volume is not attached; snapshot and delete", round(cost, 2)))
    tags = _tags(resource)
    missing = [key for key in ("owner", "env") if not tags.get(key)]
    if missing:
        findings.append(Finding(rid, "untagged-resource",
            f"missing tag(s): {', '.join(missing)}", 0.0))
    return findings


def evaluate_all(resources, **kwargs):
    findings = []
    for resource in resources:
        findings.extend(evaluate(resource, **kwargs))
    return sorted(findings, key=lambda f: f.monthly_savings, reverse=True)
