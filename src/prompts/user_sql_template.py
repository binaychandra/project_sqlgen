user_sql_prompt = """
Generate a precise INSERT INTO SQL query for data transformation based on the following specifications:

### DATABASE PLATFORM
Target Database: {database_type}

### SOURCE TABLES SCHEMA
{source_schemas}

### TARGET TABLE SCHEMA
{target_schema}

### TRANSFORMATION RULES (RuleBook)
{transformation_rules}

### SPECIFIC REQUIREMENTS
- Target Table: {target_table_name}
- Primary transformation focus: Standard ETL transformation
- Data quality requirements: Ensure data completeness and referential integrity

### GENERATION REQUIREMENTS

** OUTPUT REQUIREMENTS
1. Generate exactly ONE complete INSERT INTO statement
2. Include ALL target table columns in the column list
3. Use appropriate JOINs based on transformation rules
4. Apply all transformation logic from the RuleBook
5. Add brief comments for complex transformations only
6. Implement WHERE clauses if filtering is required
7. Ensure proper SQL syntax for {database_type}

**Transformation Logic Implementation:**
1. **Keys Transformations**: Apply RuleCode logic for key generation
2. **Lookup Operations**: Implement lookup rules using appropriate JOINs
3. **Data Cleanup**: Apply cleanup rules using window functions where needed
4. **Standardization**: Implement normalization rules using CASE statements
5. **Column Mapping**: Follow exact source-to-target attribute mappings

**Quality Assurance Checklist:**
- All target columns are populated according to mapping
- JOIN conditions match the relationship rules
- Data types are compatible between source and target
- NULL handling is appropriate for optional fields
- Transformation rules from RuleBook are correctly applied
- Table aliases are consistent and meaningful
- SQL syntax is valid for the target database system

**Error Prevention:**
1. Validate that all referenced tables and columns exist in the provided schemas
2. Ensure JOIN conditions prevent Cartesian products
3. Handle potential NULL values appropriately
4. Use proper data type conversions where needed
5. Apply business rules consistently across all transformations

### OUTPUT FORMAT

Provide the complete SQL query with:
1. **Header comment** explaining the transformation purpose
2. **Well-formatted SQL** with proper indentation and spacing
3. **Consistent target table Schema** Ensure to include all the target table columns in the generated Query.
4. **Inline comments** for complex transformation logic
5. **Validation notes** listing any assumptions made


### EXAMPLE STRUCTURE
```sql
-- Purpose: Transform source data from [SOURCE_TABLES] to target table [TARGET_TABLE]
-- Applied transformation rules: [LIST_RULE with Step <number>]

INSERT INTO [TARGET_TABLE] (
    column1,
    column2,
    -- ... all target columns
)
SELECT 
    [transformation_logic] AS column1,
    [transformation_logic] AS column2,
    -- ... corresponding transformations
FROM [primary_source_table] AS alias1
[JOIN_TYPE] [secondary_table] AS alias2 
    ON [join_condition]
    AND alias2.[joining_column] IS NOT NULL   -- Mandatory: filter out NULL join keys
-- Additional JOINs as needed
WHERE [filtering_conditions_if_any];

Generate the complete, executable SQL query now with no additional text.
"""