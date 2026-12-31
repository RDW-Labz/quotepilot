"""QuotePilot quote engine — deterministic quote generation for trades."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional

# Trade profiles: default unit costs and labor rates
TRADES = {
    "general": {"name": "General Contracting", "labor_rate": 85, "margin": 0.20, "tax": 0.085},
    "plumbing": {"name": "Plumbing", "labor_rate": 95, "margin": 0.22, "tax": 0.085},
    "electrical": {"name": "Electrical", "labor_rate": 100, "margin": 0.22, "tax": 0.085},
    "hvac": {"name": "HVAC", "labor_rate": 90, "margin": 0.20, "tax": 0.085},
    "painting": {"name": "Painting", "labor_rate": 65, "margin": 0.25, "tax": 0.085},
    "landscaping": {"name": "Landscaping", "labor_rate": 60, "margin": 0.25, "tax": 0.085},
    "roofing": {"name": "Roofing", "labor_rate": 80, "margin": 0.20, "tax": 0.085},
    "concrete": {"name": "Concrete", "labor_rate": 75, "margin": 0.20, "tax": 0.085},
}

# Common line-item catalog (material cost per unit)
CATALOG = {
    "drywall_sheet": {"name": "Drywall sheet 4x8", "cost": 14.0, "unit": "sheet"},
    "lumber_2x4": {"name": "Lumber 2x4x8", "cost": 5.5, "unit": "pc"},
    "concrete_bag": {"name": "Concrete bag 80lb", "cost": 6.0, "unit": "bag"},
    "pex_pipe": {"name": "PEX pipe 1/2in", "cost": 2.2, "unit": "ft"},
    "wire_romex": {"name": "Romex 12/2", "cost": 1.1, "unit": "ft"},
    "paint_gal": {"name": "Paint gallon", "cost": 28.0, "unit": "gal"},
    "shingle_bundle": {"name": "Roofing shingle bundle", "cost": 18.0, "unit": "bundle"},
    "fixture": {"name": "Fixture (mid-grade)", "cost": 120.0, "unit": "ea"},
    "permit": {"name": "Permit fee", "cost": 150.0, "unit": "ea"},
}


@dataclass
class LineItem:
    description: str
    qty: float
    unit: str
    unit_cost: float
    labor_hours: float = 0.0

    @property
    def material_total(self) -> float:
        return round(self.qty * self.unit_cost, 2)

    @property
    def labor_total(self) -> float:
        return round(self.labor_hours * 0, 2)  # filled in by engine


@dataclass
class Quote:
    number: str
    trade: str
    customer: str
    job: str
    items: list[dict] = field(default_factory=list)
    subtotal: float = 0.0
    labor: float = 0.0
    margin: float = 0.0
    tax: float = 0.0
    total: float = 0.0
    valid_days: int = 30


def generate_quote(
    trade: str,
    customer: str,
    job: str,
    items: list[dict],
    labor_rate: Optional[float] = None,
    margin: Optional[float] = None,
) -> Quote:
    """Build a quote from line items.

    items: list of {"catalog": key, "qty": float} OR {"description": str, "qty": float, "unit_cost": float, "labor_hours": float}
    """
    profile = TRADES.get(trade, TRADES["general"])
    rate = labor_rate if labor_rate is not None else profile["labor_rate"]
    marg = margin if margin is not None else profile["margin"]

    lines = []
    subtotal = 0.0
    labor = 0.0
    for it in items:
        if "catalog" in it and it["catalog"] in CATALOG:
            c = CATALOG[it["catalog"]]
            qty = float(it.get("qty", 1))
            desc = c["name"]
            unit_cost = c["cost"]
            unit = c["unit"]
            labor_hours = float(it.get("labor_hours", 0))
        else:
            desc = it.get("description", "Item")
            qty = float(it.get("qty", 1))
            unit_cost = float(it.get("unit_cost", 0))
            unit = it.get("unit", "ea")
            labor_hours = float(it.get("labor_hours", 0))
        mat = round(qty * unit_cost, 2)
        lab = round(labor_hours * rate, 2)
        subtotal += mat
        labor += lab
        lines.append({
            "description": desc, "qty": qty, "unit": unit,
            "unit_cost": unit_cost, "material": mat,
            "labor_hours": labor_hours, "labor": lab,
        })

    subtotal = round(subtotal, 2)
    labor = round(labor, 2)
    base = subtotal + labor
    margin_amt = round(base * marg, 2)
    tax_rate = profile["tax"]
    tax = round((base + margin_amt) * tax_rate, 2)
    total = round(base + margin_amt + tax, 2)

    import hashlib, time
    num = "QP-" + hashlib.md5(f"{customer}{job}{time.time()}".encode()).hexdigest()[:6].upper()

    return Quote(
        number=num, trade=profile["name"], customer=customer, job=job,
        items=lines, subtotal=subtotal, labor=labor, margin=margin_amt,
        tax=tax, total=total,
    )


def quote_to_text(q: Quote) -> str:
    lines = [
        f"QUOTE {q.number}",
        f"Trade: {q.trade}",
        f"Customer: {q.customer}",
        f"Job: {q.job}",
        "-" * 40,
    ]
    for it in q.items:
        lines.append(f"  {it['description']} x{it['qty']} {it['unit']}  ${it['material']:.2f}")
        if it["labor"]:
            lines.append(f"    labor {it['labor_hours']}h  ${it['labor']:.2f}")
    lines += ["-" * 40,
              f"Subtotal: ${q.subtotal:.2f}",
              f"Labor:    ${q.labor:.2f}",
              f"Margin:   ${q.margin:.2f}",
              f"Tax:      ${q.tax:.2f}",
              f"TOTAL:    ${q.total:.2f}",
              f"Valid {q.valid_days} days."]
    return "\n".join(lines)
