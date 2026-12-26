from abc import ABC, abstractmethod

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from app.core.exceptions import ServiceNotConfiguredError
from app.services.rag.language import SupportedLanguage
from app.services.rag.prompts import (
    RAGStructuredOutput,
    build_grounded_system_prompt,
    format_context_passages,
)
from app.services.vectorstore.base import RetrievedChunk


class BaseLLMGenerator(ABC):
    """Abstract LLM interface for query formulation and grounded answer synthesis."""

    @abstractmethod
    def prepare_search_queries(
        self,
        question: str,
        history: list[tuple[str, str]],
        detected_lang: SupportedLanguage,
    ) -> list[str]:
        """Return standalone search query + optional cross-lingual English search query."""

    @abstractmethod
    def generate_grounded_answer(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        target_lang: SupportedLanguage,
        module: str,
        history: list[tuple[str, str]],
    ) -> RAGStructuredOutput:
        """Synthesize a verified, cited structured response strictly from retrieved chunks."""


class OpenAIRAGGenerator(BaseLLMGenerator):
    """Production LangChain ChatOpenAI generator with structured output enforcement."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        resolved_key = (api_key if api_key is not None else settings.openai_api_key).strip()
        if not resolved_key or resolved_key.startswith("your-"):
            raise ServiceNotConfiguredError("OpenAI Chat LLM", "OPENAI_API_KEY")
        self._llm = ChatOpenAI(
            api_key=resolved_key,
            model=model or settings.openai_chat_model,
            temperature=0.1,
        )

    def prepare_search_queries(
        self,
        question: str,
        history: list[tuple[str, str]],
        detected_lang: SupportedLanguage,
    ) -> list[str]:
        queries = [question.strip()]
        if not history and detected_lang == "en":
            return queries

        history_text = "\n".join(f"{role.upper()}: {text}" for role, text in history[-6:])
        prompt = (
            "Rewrite the user's latest question as a concise standalone search query resolving any pronouns "
            "from the conversation history. If the question is in Telugu or Hindi, also output a concise "
            "English search translation on a second line labeled `EN:` to aid cross-lingual retrieval against "
            "English official government documents. Output ONLY 1 or 2 lines."
        )
        user_msg = f"Conversation History:\n{history_text or 'None'}\n\nLatest Question:\n{question}"
        try:
            resp = self._llm.invoke([SystemMessage(content=prompt), HumanMessage(content=user_msg)])
            lines = [ln.strip() for ln in str(resp.content).splitlines() if ln.strip()]
            for line in lines:
                cleaned = line[3:].strip() if line.upper().startswith("EN:") else line
                if cleaned and cleaned not in queries:
                    queries.append(cleaned)
        except Exception:
            # Never fail retrieval if optional query expansion errors out
            pass
        return queries[:3]

    def generate_grounded_answer(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        target_lang: SupportedLanguage,
        module: str,
        history: list[tuple[str, str]],
    ) -> RAGStructuredOutput:
        system_prompt = build_grounded_system_prompt(target_lang=target_lang, module=module)
        context_block = format_context_passages(chunks)
        history_block = "\n".join(f"{r.upper()}: {t}" for r, t in history[-6:])

        human_content = (
            f"Recent Conversation History:\n{history_block or 'None'}\n\n"
            f"Retrieved Official Passages:\n{context_block}\n\n"
            f"User Question:\n{question}"
        )
        structured_llm = self._llm.with_structured_output(RAGStructuredOutput)
        result = structured_llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=human_content)]
        )
        assert isinstance(result, RAGStructuredOutput)
        return result
