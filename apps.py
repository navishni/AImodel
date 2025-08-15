import sys
print("Python executing this script:", sys.executable)
from setup import get_embedding_function, get_vector_store, create_rag_chain


embedding = get_embedding_function()
vector_store = get_vector_store(embedding)
rag_chain = create_rag_chain(vector_store)


def answer_question(user_question):
    print(f"DEBUG (app.py): user_question received: '{user_question}' (Type: {type(user_question)})")

    if not user_question.strip():
        print("DEBUG (app.py): No question provided.")
        return "❗ Please enter a question."
    try:
        rag_response = rag_chain.invoke(user_question)
        print(f"DEBUG (app.py): rag_chain.invoke returned: '{rag_response}' (Type: {type(rag_response)})")
        return rag_chain.invoke(user_question)
    except Exception as e:
        return f"⚠️ Error: {e}"

