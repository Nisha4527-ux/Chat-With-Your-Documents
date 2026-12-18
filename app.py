
import streamlit as st
from document_processor import extract_text_from_pdf, split_text
from rag_pipeline import create_vector_store, ask_question

st.set_page_config(page_title="Chat With Your Documents", page_icon="📄")

st.title("📄 Chat With Your Documents")
st.write("Upload a PDF and ask questions about its content.")

uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])

if uploaded_file:
    if st.button("Process Document"):
        with st.spinner("Reading and processing your document..."):
            text = extract_text_from_pdf(uploaded_file)

            if not text.strip():
                st.error("No readable text found in this PDF.")
            else:
                chunks = split_text(text)
                index, chunks = create_vector_store(chunks)

                st.session_state.index = index
                st.session_state.chunks = chunks
                st.session_state.processed = True

                st.success("Document processed successfully!")

if st.session_state.get("processed", False):
    question = st.text_input("Ask a question about your document")

    if st.button("Get Answer") and question.strip():
        with st.spinner("Finding your answer..."):
            try:
                answer = ask_question(
                    question,
                    st.session_state.index,
                    st.session_state.chunks
                )
                st.subheader("Answer")
                st.write(answer)
            except Exception as e:
                st.error(f"Error: {e}")
