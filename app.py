import streamlit as st
from bedrock_utils import (
    valid_prompt,
    generate_sql,
    execute_sql,
    format_sql_results
)

# ===========================
# UI HEADER
# ===========================

st.title("Intelligent Document Querying System")

st.sidebar.header("Configuration")

model_id = st.sidebar.selectbox(
    "Select LLM Model",
    [
        "anthropic.claude-3-haiku-20240307-v1:0",
        "anthropic.claude-3-5-sonnet-20240620-v1:0"
    ]
)

temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 1.0)
top_p = st.sidebar.slider("Top_P", 0.0, 1.0, 1.0)



# ===========================
# CHAT HISTORY
# ===========================

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])



# ===========================
# MAIN CHAT
# ===========================

if prompt := st.chat_input("Ask your SQL question:"):

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # Always True now
    if valid_prompt(prompt, model_id):

        # Step 1 — SQL generation
        sql_query = generate_sql(prompt, model_id)

        # Step 2 — SQL execution
        sql_output = execute_sql(sql_query)

        # Step 3 — Format results
        formatted_rows = (
            sql_output if isinstance(sql_output, str)
            else format_sql_results(sql_output)
        )

        # Step 4 — Build output
        final_response = (
            "### 📝 Generated SQL\n"
            + "```\n" + sql_query + "\n```\n\n"
            + "### 📊 SQL Query Results\n"
            + str(formatted_rows)
        )

    else:
        final_response = "Your question is not allowed."

    with st.chat_message("assistant"):
        st.markdown(final_response)

    st.session_state.messages.append({"role": "assistant", "content": final_response})
