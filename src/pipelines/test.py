[
    {
        "SourceTable": "src_entityA",
        "SourceAttribute": "id",
        "TargetTable": "EntityA",
        "TargetAttribute": "EntityARef",
        "TransformType": "Rename",
        "JoinKeys": null,
        "WhatItDoes": null,
        "Example": null,
        "PseudoLogic": "id AS EntityARef"
    },
    {
        "SourceTable": "src_entityA",
        "SourceAttribute": "id",
        "TargetTable": "EntityA",
        "TargetAttribute": "RawEntityAID",
        "TransformType": "Rule: LINEAGE_RAW_ID",
        "JoinKeys": null,
        "WhatItDoes": "Copy the raw natural key into a dedicated lineage column; not for joins or uniqueness",
        "Example": "EntityID AS RawEntityID",
        "PseudoLogic": "id AS RawEntityAID; NaturalKey AS Raw<Entity>ID"
    },
    {
        "SourceTable": "src_entityA",
        "SourceAttribute": "system_name",
        "TargetTable": "EntityA",
        "TargetAttribute": "SourceSystemCode",
        "TransformType": "Rule: MAP_SOURCE_CODE",
        "JoinKeys": "systems.system_name = src_entityA.system_name",
        "WhatItDoes": "Resolve a standardized SourceSystemCode via a small Systems dictionary",
        "Example": "SELECT code FROM Systems WHERE system_name = 'SystemA'",
        "PseudoLogic": "MAP_SOURCE_CODE(system_name); SELECT code FROM Systems WHERE system_name = <InputSystem>"
    },
    {
        "SourceTable": "src_entityA",
        "SourceAttribute": "status",
        "TargetTable": "EntityA",
        "TargetAttribute": "Status",
        "TransformType": "Straight Move",
        "JoinKeys": null,
        "WhatItDoes": null,
        "Example": null,
        "PseudoLogic": "status"
    }
]