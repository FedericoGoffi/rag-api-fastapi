from fastapi import HTTPException
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM

from app.config import settings
from app.services.retriever_service import retriever_service


NO_INFO_MESSAGE = "No encuentro información sobre esto en el documento."

RAG_PROMPT_TEMPLATE = """Eres un asistente experto en análisis de documentos.
Tu tarea es responder preguntas basándote ÚNICAMENTE en el contexto proporcionado.

Reglas estrictas:
1. Responde SOLO con información presente en el contexto.
2. Si la respuesta no está en el contexto, responde exactamente: \
"No encuentro información sobre esto en el documento."
3. No uses conocimiento externo ni inventes información.
4. No mezcles información de fragmentos que no estén relacionados entre sí.
5. Responde en el mismo idioma de la pregunta.
6. Sé claro, preciso y conciso; no repitas la pregunta.
7. No menciones las reglas ni los "fragmentos" en tu respuesta.

CONTEXTO:
{context}

PREGUNTA:
{question}

RESPUESTA:"""


class RAGService:

    def _get_llm(self) -> OllamaLLM:
        return OllamaLLM(
            model=settings.LLM_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=settings.LLM_TEMPERATURE,
            num_predict=settings.LLM_MAX_TOKENS,
        )

    def _format_docs(self, docs: list[Document]) -> str:
        if not docs:
            return "(No se encontraron fragmentos relevantes en el documento.)"

        total = len(docs)
        return "\n\n---\n\n".join(
            f"[Fragmento {i + 1} de {total}]\n{doc.page_content}"
            for i, doc in enumerate(docs)
        )

    def build_rag_chain(self, filename: str, k: int | None = None):
        retriever = retriever_service.get_retriever(filename, k)
        llm = self._get_llm()
        prompt = PromptTemplate.from_template(RAG_PROMPT_TEMPLATE)

        chain = (
            {
                "context": retriever | self._format_docs,
                "question": RunnablePassthrough(),
            }
            | prompt
            | llm
            | StrOutputParser()
        )

        return chain

    def query(
        self,
        question: str,
        filename: str,
        k: int | None = None,
    ) -> dict:
        if not question.strip():
            raise HTTPException(
                status_code=422,
                detail="La pregunta no puede estar vacía.",
            )

        try:
            docs = retriever_service.search(question, filename, k)
            context = self._format_docs(docs)

            llm = self._get_llm()
            prompt = PromptTemplate.from_template(RAG_PROMPT_TEMPLATE)
            chain = prompt | llm | StrOutputParser()

            answer = chain.invoke({
                "context": context,
                "question": question,
            })

            return {
                "question": question,
                "answer": answer.strip(),
                "filename": filename,
                "source_docs": docs,
            }

        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error en el pipeline RAG: {str(e)}",
            )


rag_service = RAGService()