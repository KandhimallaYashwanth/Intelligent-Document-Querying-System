import boto3
from botocore.exceptions import ClientError
import json

# ===========================
# AWS CLIENTS
# ===========================

bedrock = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-west-2'   # Change to your region if needed
)

rds = boto3.client(
    service_name="rds-data",
    region_name="us-west-2"
)

# ===========================
# RDS CONFIG
# ===========================

CLUSTER_ARN = "arn:aws:rds:us-west-2:YOUR-CLUSTER-ARN"
SECRET_ARN = "arn:aws:secretsmanager:us-west-2:YOUR-RDS-SECRET"
DB_NAME = "yourdbname"



# ===========================
# ALWAYS VALID (no classifier)
# ===========================

def valid_prompt(prompt, model_id):
    return True



# ===========================
# LLM RESPONSE
# ===========================

def generate_response(prompt, model_id, temperature, top_p):
    try:
        messages = [{
            "role": "user",
            "content": [{"type": "text", "text": prompt}]
        }]

        response = bedrock.invoke_model(
            modelId=model_id,
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "messages": messages,
                "max_tokens": 500,
                "temperature": temperature,
                "top_p": top_p
            })
        )

        return json.loads(response["body"].read())["content"][0]["text"]

    except Exception as e:
        return f"Error generating response: {e}"



# ===========================
# SQL GENERATION
# ===========================

def generate_sql(question, model_id):
    sql_prompt = f"""
Convert this question into a valid SQL query.
Return ONLY SQL.

Question:
{question}
"""
    try:
        sql = generate_response(sql_prompt, model_id, 0.1, 0.9)
        return sql.strip()

    except Exception as e:
        return f"SQL Generation Error: {e}"



# ===========================
# SQL EXECUTION
# ===========================

def execute_sql(sql):
    try:
        response = rds.execute_statement(
            resourceArn=CLUSTER_ARN,
            secretArn=SECRET_ARN,
            database=DB_NAME,
            sql=sql,
        )
        return response.get("records", [])

    except Exception as e:
        return f"SQL Execution Error: {e}"



# ===========================
# FORMAT RESULTS
# ===========================

def format_sql_results(records):
    formatted = []
    for rec in records:
        row = [list(col.values())[0] for col in rec]
        formatted.append(row)
    return formatted
