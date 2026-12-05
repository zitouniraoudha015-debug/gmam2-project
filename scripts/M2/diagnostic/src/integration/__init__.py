"""
Integration package: adapters for reading M1/M2/M3 exports into a common
internal schema, without importing any M1/M2/M3 implementation code.

Purpose: provide `shared_dataset_loader.CommonRecord`/`CommonDataset` schema
and per-component adapters (m1_adapter, m2_adapter, m3_adapter) that return
a clearly-typed result, including an explicit MISSING status when a dataset
is absent — never a silent empty result.

Status: IMPLEMENTED for M1 and M3 (read-only, schema discovery from actual
columns, no hard-coded assumptions beyond what was verified in
docs/existing_data_inventory.md). M2 adapter is IMPLEMENTED for consumption,
PARTIAL for production pending the quality concern noted in the inventory.
"""
from .shared_dataset_loader import CommonRecord, CommonDataset, DataType, LoadStatus
from .m1_adapter import load_m1_demand
from .m2_adapter import load_m2_consumption, load_m2_production
from .m3_adapter import load_m3_benchmark, load_m3_production

__all__ = [
    "CommonRecord",
    "CommonDataset",
    "DataType",
    "LoadStatus",
    "load_m1_demand",
    "load_m2_consumption",
    "load_m2_production",
    "load_m3_benchmark",
    "load_m3_production",
]
