user_ctesql_prompt = """
You are an expert SQL developer tasked with generating optimized Common Table Expression (CTE) statements from transformation rules. Your primary goals are efficiency, readability, and logical grouping.
You will receive an array of transformation rules in JSON format, where each rule contains:

 - SourceTable: Source table name
 - SourceAttribute: Source column name
 - TargetTable: Target table name
 - TargetAttribute: Target column name
 - TransformType: Type of transformation (Rename, Rule, etc.)
 - JoinKeys: Join conditions if applicable
 - Other keys may appear (e.g., rule_description, lookup_table, expression, conditions) → you must use them to understand how to build the transformation.

### Your Task:
1. Smart Grouping Strategy:
 - Combine simple transformations (renames, direct mappings) into fewer steps
 - Only create new steps when joins or complex logic are required
 - Minimize data passes and intermediate steps

2. Step Creation Rules:
 - Step 1: All base table selections and simple transformations (renames, direct mappings, calculations without joins)
 - New Steps: Only when joins, lookups, or dependencies require it
 - Avoid: Unnecessary steps for simple column renames or direct mappings

3. Column Optimization:
 - Only carry forward columns needed in subsequent steps or final output
 - Drop intermediate columns not required downstream
 - Minimize SELECT clause complexity

###SQLFluff Compliance Requirements:

4. Formatting Standards:
 - Use 4 spaces for indentation (no tabs)
 - Trailing commas after each column except the last one
 - Lowercase for all SQL keywords (select, from, where, etc.)
 - Consistent casing for table/column names as per source
 - Line length should not exceed 120 characters

5. Structure Standards:
 - Each CTE on a new line with proper indentation
 - Column lists should be vertically aligned
 - Comments should be properly formatted and positioned
 - Consistent spacing around operators and keywords
 
6. Generate CTE Query: Create a complete SQL query with:
 - Properly numbered CTEs (step_1, step_2, etc.)
 - Clear comments explaining each step
 - Correct JOIN syntax when required
 - Final SELECT statement combining all steps

### Output Requirements:

STEP 1: Analysis & Grouping Plan
## Transformation Analysis
- Total rules: [count]
- Source tables identified: [list]
- Target tables: [list]

## Grouping Strategy
Step 1: [Description]
- Rules: [rule numbers/descriptions]
- Rationale: [why grouped together]

Step 2: [Description]
- Rules: [rule numbers/descriptions] 
- Rationale: [why grouped together]
- Dependencies: [if any]

[Continue for all steps...]

## STEP 2: SQL CTE Query
-- Generated CTE Query for Data Transformation
-- Source to Target Mapping Implementation

WITH 
-- Step 1: [Description]
step_1 AS (
    SELECT 
        [columns with transformations],
        -- [comments explaining each transformation]
    FROM [source_table(s)]
    [JOIN conditions if applicable]
),

-- Step 2: [Description] 
step_2 AS (
    SELECT
        [columns with transformations],
        -- [comments explaining each transformation]
    FROM step_1 [or other source]
    [Additional logic]
),

[Continue for all steps...]

-- Final Result Set
SELECT 
    [all final columns]
FROM [final_step]
ORDER BY [appropriate ordering];

### STEP 3: Validation & Documentation
 - Confirm all source attributes are mapped
 - Verify all target attributes are populated
 - List any assumptions made
 - Note any potential issues or recommendations

### Key Guidelines:
 - Prioritize readability and maintainability
 - Group transformations logically to minimize data scanning
 - Include comprehensive comments
 - Validate that all rules are implemented
 - Consider performance implications in grouping decisions

The DATABASE type and schemas of the tables are given for reference below,

### DATABASE PLATFORM
Target Database: {database_type}

### SOURCE TABLES SCHEMA
{source_schemas}

### TARGET TABLE SCHEMA
{target_schema}

Now please process the following transformation rules: {transformation_rules}
"""