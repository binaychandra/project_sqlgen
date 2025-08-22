from __future__ import annotations
from typing import Dict, Any
from data.models import QueryOutput, get_schema
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from services.llm import get_chat_model, get_chat_model_ollama
from prompts.system_prompt import sql_system_prompt
from prompts.user_sql_template import user_sql_prompt
from prompts.user_cte_sql_template import user_ctesql_prompt
from pipelines.template_processing_pipeline import process_transformation_rules
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
from pathlib import Path

import os
load_dotenv()


# Ensure src is on sys.path when running this file directly
# THIS_DIR = os.path.dirname(__file__)
# SRC_ROOT = os.path.abspath(os.path.join(THIS_DIR, os.pardir))
# if SRC_ROOT not in sys.path:
#     sys.path.insert(0, SRC_ROOT)


def format_user_prompt(target_tbl, transformation_rules) -> str:
    target_schema = get_schema([target_tbl])
    all_source_tbl_schema = get_schema(['src_entityA', 'src_entityB', 
                                        'dim_lookup', 'dim_category', 
                                        'systems', 'bridge_entityA_category'])
        
    # Format all inputs for the prompt
    formatted_inputs = {
        "database_type": "SQL",
        "source_schemas": all_source_tbl_schema,
        "target_schema": target_schema,
        "transformation_rules": transformation_rules,
        "target_table_name": target_tbl
    }

    # Create the user prompt
    # user_prompt = user_sql_prompt.format(**formatted_inputs)
    user_prompt = user_ctesql_prompt.format(**formatted_inputs)
    return user_prompt

def build_text2sql_pipeline(
        report_mapping_file: Path, 
        rule_book_file: Path
        ) -> str:

    llm = get_chat_model()
    llm_withstructured_output = llm.with_structured_output(QueryOutput)

    lst_alltargettbl_transformation = process_transformation_rules(report_mapping_file, rule_book_file)
    print(f"The length of lst_alltargettbl_transformation is: {len(lst_alltargettbl_transformation)}=====")
    print(lst_alltargettbl_transformation[0][1])
    
    lst_user_messages, lst_target_tables = [], []
    for item in lst_alltargettbl_transformation:
        user_prompt = format_user_prompt(item[0], item[1])
        user_message = [
            SystemMessage(content=sql_system_prompt),
            HumanMessage(content=user_prompt)
        ]
        lst_user_messages.append(user_message)
        lst_target_tables.append(item[0])

    llm_sqloutput = llm_withstructured_output.batch(lst_user_messages)
    lst_final_query = [item['query'] for item in llm_sqloutput]
    final_query_dict = dict(zip(lst_target_tables, lst_final_query))

    return final_query_dict

if __name__ == "__main__":
    report_mapping_file = Path(r"C:\Users\PD817AE\OneDrive - EY\Desktop\SQLgen\project_sqlgen\ai_synthetic\mappings\report_mapping.xlsx")
    rule_book_file = Path(r"C:\Users\PD817AE\OneDrive - EY\Desktop\SQLgen\project_sqlgen\ai_synthetic\rules\rulebook.xlsx")

    final_query = build_text2sql_pipeline(
        report_mapping_file=report_mapping_file,
        rule_book_file=rule_book_file
    )
    print("====== The Final Query is ======")
    print(final_query)
