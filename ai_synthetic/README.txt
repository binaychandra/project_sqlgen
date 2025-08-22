===============================================================

Contents
--------
- rules/rulebook.xlsx           : Generalized rulebook with JOIN, key generation, dedup, etc.
- mappings/report_mapping.xlsx  : Target & source mapping with join keys & pseudo-logic
- data/                         : Fictitious CSVs for SystemA, SystemB, and related dimensions/bridges

Key Changes in v3
-----------------
All entity/system/table names are generic (SystemA, SystemB, EntityA, EntityB, etc.)
Safe for internal POCs - no resemblance to client schema or rules.
Includes JOIN_BRIDGE and JOIN_LOOKUP transformations for complexity.

Example Join Scenarios
----------------------
EntityB → dim_lookup (JOIN_LOOKUP)
EntityA → bridge_entityA_category → dim_category (JOIN_BRIDGE + aggregation)
