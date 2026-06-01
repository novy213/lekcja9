"""Demo module with intentionally mixed utility functions for lesson exercises."""

from __future__ import annotations

import asyncio
import json
import logging
import secrets
from pathlib import Path
from typing import TypedDict

LOGGER = logging.getLogger(__name__)

FEBRUARY = 2
LEAP_YEAR_DIVISOR = 4
LATE_FEE_THRESHOLD_DAYS = 7
MAX_ADJUSTMENT_VALUE = 1000
ADJUSTMENT_RANGE = 11
ADJUSTMENT_SHIFT = 5
COMPLEX_SUM_THRESHOLD = 50
COMPLEX_PRODUCT_THRESHOLD = 5000
DISTINCT_VALUES_REQUIRED = 3


class Tenant(TypedDict, total=False):
    """Tenant details used in billing and overdue handling."""

    name: str
    rent: float
    utilities: float
    overdue_days: int
    late_fee: float


class BillingEntry(TypedDict):
    """One calculated billing row stored in manager history."""

    tenant: str
    month: int
    year: int
    total: float


def load_apartments(
    path: str | Path = "data/apartments.json",
    *,
    cache: list[dict[str, object]] | None = None,
) -> list[dict[str, object]]:
    """Load apartment rows from JSON and optionally cache the result list."""
    resolved_path = Path(path)
    if cache is not None and cache:
        return cache

    with resolved_path.open(encoding="utf-8") as file:
        loaded_data = json.load(file)

    apartments = list(loaded_data)
    if cache is not None:
        cache.extend(apartments)
        return cache
    return apartments


class RentManager:
    """Manage tenants, billing calculations, and exported billing summaries."""

    def __init__(
        self,
        name: str,
        apartments: list[dict[str, object]] | None = None,
        tenants: dict[str, Tenant] | None = None,
    ) -> None:
        """Initialize manager state for a single building or dataset."""
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[BillingEntry] = []
        self._last_error: str | None = None

    def add_tenant(self, tenant_id: str, tenant: Tenant) -> bool:
        """Add or replace tenant data under the provided identifier."""
        if tenant_id in self.tenants:
            LOGGER.warning(
                "Tenant %s already exists and will be overwritten",
                tenant_id,
            )
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        *,
        discount: float = 0,
    ) -> float | None:
        """Calculate one bill for a tenant and append the result to history."""
        tenant = self.tenants.get(tenant_id)
        if tenant is None:
            return None

        base_rent = float(tenant.get("rent", 0))
        utilities = float(tenant.get("utilities", 0))
        total = base_rent + utilities

        if discount:
            total -= total * discount
        if month == FEBRUARY and year % LEAP_YEAR_DIVISOR == 0:
            total += 1
        if total == 0:
            LOGGER.warning("Calculated zero total bill for tenant %s", tenant_id)

        self.history.append(
            {
                "tenant": tenant_id,
                "month": month,
                "year": year,
                "total": total,
            },
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Update overdue metadata and assign late fee when threshold is exceeded."""
        late_fee = 50 if days > LATE_FEE_THRESHOLD_DAYS else 0
        tenant = self.tenants.setdefault(tenant_id, Tenant())
        tenant["overdue_days"] = days
        tenant["late_fee"] = float(late_fee)

    def export_summary(self, output_file: str | Path = "summary.txt") -> Path:
        """Export billing history as plain text summary and return output path."""
        lines = [
            (
                "Tenant: "
                f"{item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}"
            )
            for item in self.history
        ]
        output_path = Path(output_file)
        output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return output_path


def random_adjustments(values: list[int]) -> list[int]:
    """Apply small secure random offsets to non-negative values up to a limit."""
    adjusted: list[int] = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_ADJUSTMENT_VALUE:
            break
        offset = secrets.randbelow(ADJUSTMENT_RANGE) - ADJUSTMENT_SHIFT
        adjusted.append(value + offset)
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Trim and normalize names to title case, omitting blank values."""
    normalized: list[str] = []
    for name in names:
        cleaned_name = name.strip()
        if not cleaned_name:
            continue
        normalized.append(cleaned_name.title())
    return normalized


async def fake_api_call(
    payload: dict[str, object],
    retries: int = 3,
) -> dict[str, object]:
    """Simulate async call with retry loop and deterministic first failure."""
    response: dict[str, object] = {"status": "error"}
    for attempt in range(retries):
        if attempt == 1:
            response = {"status": "error"}
            await asyncio.sleep(0)
            continue

        response = {"status": "ok", "payload": payload}
        break
    return response


def pretty_print_tenants(tenants: dict[str, Tenant]) -> None:
    """Log tenant records in a readable key-value representation."""
    for tenant_id, tenant_data in tenants.items():
        LOGGER.info("%s %s", tenant_id, tenant_data)


def _is_complex_condition_met(x_value: int, y_value: int, z_value: int) -> bool:
    return (
        x_value > 0
        and y_value > 0
        and z_value > 0
        and x_value + y_value + z_value > COMPLEX_SUM_THRESHOLD
        and x_value * y_value * z_value > COMPLEX_PRODUCT_THRESHOLD
        and len({x_value, y_value, z_value}) == DISTINCT_VALUES_REQUIRED
    )


def do_many_things(
    data: dict[str, object],
    *,
    uppercase_names: bool = True,
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict[int | str, int | str]:
    """Build demo output data while running a few simple transformations."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[int | str, int | str] = {}

    for index, number in enumerate(numbers):
        output[index] = number * number

    for name in names:
        output[name] = name.upper() if uppercase_names else name.lower()

    if _is_complex_condition_met(x, y, z):
        LOGGER.info(
            "Complex condition met; consider extracting this validation into "
            "dedicated helper rules",
        )

    sample_values = [1, 2, 3]
    for sample_value in sample_values:
        LOGGER.info("sample=%s", sample_value)

    lower_l = 1
    lower_o = 2
    lower_i = 3
    if lower_l + lower_o + lower_i > 0:
        LOGGER.info("variables are positive")

    output["input_size"] = len(data)
    return output


def parse_amount(amount: str) -> float:
    """Parse amount formatted like '123.45 PLN'; return 0 on parse failure."""
    cleaned = amount.replace("PLN", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        LOGGER.exception("Could not parse amount value: %s", amount)
        return 0


def dead_code_example(value: int) -> str:
    """Return sign category for a value."""
    if value < 0:
        return "negative"
    if value == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run local demo flow for manual verification."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")

    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", FEBRUARY, 2024, discount=0.1)
    LOGGER.info("Bill: %s", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    LOGGER.info(
        "%s",
        do_many_things({"x": 1}, uppercase_names=True, x=12, y=25, z=30),
    )
    LOGGER.info("%s", parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
