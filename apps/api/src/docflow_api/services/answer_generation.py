from collections.abc import Callable, Iterable
from dataclasses import dataclass

from docflow_shared import MessageStatus
from sqlalchemy.orm import Session

from docflow_api.db import Conversation
from docflow_api.services.conversations import (
    CitationInput,
    append_user_message,
    complete_assistant_message,
    create_assistant_message,
    fail_assistant_message,
    list_messages,
)
from docflow_api.services.llm import LlmClient, LlmDelta, LlmServiceError, PromptMessage
from docflow_api.services.retrieval import RetrievalResult, RetrievalServiceError

MAX_HISTORY_MESSAGES = 6
MAX_CONTEXT_CHARS = 3000

RetrieveContexts = Callable[..., RetrievalResult]


class AnswerGenerationError(RuntimeError):
    pass


@dataclass(frozen=True)
class AnswerEvent:
    type: str
    content: str | None = None
    message_id: str | None = None
    citations: list[CitationInput] | None = None
    error_message: str | None = None


def generate_answer_events(
    session: Session,
    *,
    conversation_id: str,
    question: str,
    llm_client: LlmClient,
    retrieve_contexts: RetrieveContexts,
) -> Iterable[AnswerEvent]:
    conversation = session.get(Conversation, conversation_id)
    if conversation is None:
        raise AnswerGenerationError("conversation not found")

    user_message = append_user_message(
        session,
        conversation_id=conversation_id,
        content=question,
    )
    assistant_message = create_assistant_message(
        session,
        conversation_id=conversation_id,
        status=MessageStatus.STREAMING,
    )
    yield AnswerEvent(type="started", message_id=assistant_message.id)

    try:
        retrieval_result = retrieve_contexts(
            dataset_id=conversation.ragflow_dataset_id,
            question=question,
        )
        prompt_messages = build_prompt_messages(
            session,
            conversation_id=conversation_id,
            question=question,
            contexts=retrieval_result.contexts,
            current_user_message_id=user_message.id,
        )
        answer_parts: list[str] = []
        for delta in llm_client.stream(prompt_messages):
            if not delta.content:
                continue
            answer_parts.append(delta.content)
            yield AnswerEvent(
                type="delta",
                message_id=assistant_message.id,
                content=delta.content,
            )

        answer = "".join(answer_parts).strip()
        citations = [context.citation for context in retrieval_result.contexts]
        completed = complete_assistant_message(
            session,
            message_id=assistant_message.id,
            content=answer,
            citations=citations,
        )
        if citations:
            yield AnswerEvent(
                type="citations",
                message_id=completed.id,
                citations=citations,
            )
        yield AnswerEvent(type="completed", message_id=completed.id, content=answer)
    except (RetrievalServiceError, LlmServiceError) as exc:
        failed = fail_assistant_message(
            session,
            message_id=assistant_message.id,
            error_message=str(exc),
        )
        yield AnswerEvent(
            type="error",
            message_id=failed.id,
            error_message=failed.error_message,
        )


def build_prompt_messages(
    session: Session,
    *,
    conversation_id: str,
    question: str,
    contexts: list,
    current_user_message_id: str,
) -> list[PromptMessage]:
    history = list_messages(session, conversation_id) or []
    history_messages = [
        PromptMessage(role=message.role, content=message.content)
        for message in history
        if message.id != current_user_message_id and message.content.strip()
    ][-MAX_HISTORY_MESSAGES:]
    context_text = build_context_text(contexts)
    system_content = (
        "You are DocFlow AI. Answer using the provided context. "
        "If the context is empty, say that no relevant context was found."
    )
    if context_text:
        system_content = f"{system_content}\n\nContext:\n{context_text}"
    return [
        PromptMessage(role="system", content=system_content),
        *history_messages,
        PromptMessage(role="user", content=question.strip()),
    ]


def build_context_text(contexts: list) -> str:
    parts: list[str] = []
    total = 0
    for context in contexts:
        text = context.text.strip()
        if not text:
            continue
        remaining = MAX_CONTEXT_CHARS - total
        if remaining <= 0:
            break
        clipped = text[:remaining].rstrip()
        parts.append(f"[{context.rank}] {clipped}")
        total += len(clipped)
    return "\n\n".join(parts)


class StaticLlmClient:
    def __init__(self, deltas: list[str], error: LlmServiceError | None = None) -> None:
        self.deltas = deltas
        self.error = error
        self.requests: list[list[PromptMessage]] = []

    def stream(self, messages: list[PromptMessage]) -> Iterable[LlmDelta]:
        self.requests.append(messages)
        if self.error is not None:
            raise self.error
        for delta in self.deltas:
            yield LlmDelta(content=delta)
