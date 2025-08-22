import pandas as pd
from pathlib import Path

def process_transformation_rules(report_mapping_file, rule_book_file):
    source_mapping_df = pd.read_excel(report_mapping_file, sheet_name='Source')
    rules_df = pd.read_excel(rule_book_file, sheet_name='Sheet1')

    # Add a new column 'Rule' containing the rule name if 'TransformType' starts with / contains "Rule: "
    def extract_rule(transform_type:str):
        if transform_type.startswith('Rule: '):
            return transform_type.split('Rule: ')[1]
        return None

    source_mapping_df['Rule'] = source_mapping_df['TransformType'].apply(extract_rule)

    mapping_rules_df = source_mapping_df.merge(rules_df, left_on='Rule', right_on='RuleCode', how='left')
    # Drop rows where 'Rule' is present but no matching 'RuleCode' was found
    mask_invalid_rule = mapping_rules_df['Rule'].notna() & mapping_rules_df['RuleCode'].isna()

    mapping_rules_df = mapping_rules_df.loc[~mask_invalid_rule].reset_index(drop=True)
    mapping_rules_df.drop(["System", "Notes","Rule", "RuleCode", "Category"], axis=1, inplace=True)

    # Combine PseudoLogic_x and PseudoLogic_y into a single column for easier reference
    def concat_pseudologic(row):
        left, right = row["PseudoLogic_x"], row["PseudoLogic_y"]
        if pd.notna(left) and pd.notna(right):
            return f"{left}; {right}"
        return left if pd.notna(left) else right if pd.notna(right) else None

    mapping_rules_df["PseudoLogic"] = mapping_rules_df.apply(concat_pseudologic, axis=1)

    mapping_rules_df.drop(["PseudoLogic_x", "PseudoLogic_y"], axis=1, inplace=True)

    lst_rules_targettbls = []
    for target in mapping_rules_df["TargetTable"].unique():
        maprules_target = mapping_rules_df[mapping_rules_df["TargetTable"] == target]
        task_dict = maprules_target.to_dict(orient='records')
        print(task_dict)
        task_steps = "\n \n".join([f"{i+1} - {task_dict[i]}" for i in range(len(task_dict))])
        lst_rules_targettbls.append((target, task_steps))

    return lst_rules_targettbls

if __name__ == '__main__':
    report_mapping_file = Path(r"C:\Users\PD817AE\OneDrive - EY\Desktop\SQLgen\project_sqlgen\ai_synthetic\mappings\report_mapping.xlsx")
    rule_book_file = Path(r"C:\Users\PD817AE\OneDrive - EY\Desktop\SQLgen\project_sqlgen\ai_synthetic\rules\rulebook.xlsx")

    lst_rules_targettbls = process_transformation_rules(
        report_mapping_file=report_mapping_file,
        rule_book_file=rule_book_file
    )
    print("====== The Final Query is ======")
    print(lst_rules_targettbls)
