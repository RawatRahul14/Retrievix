from uuid import uuid4

from retrievix.agent.schemas import (
    UserMemory,
    Session,
    ContextNode,
    ContextDecision,
    ContextOperation,
)

def test_memory_schemas():
    user_id = uuid4()
    session_id = uuid4()
    context_id = uuid4()
    child_context_id = uuid4()

    user = UserMemory(user_id = user_id)

    session = Session(
        session_id = session_id,
        user_id = user_id,
        active_context_id = context_id,
        context_ids = [context_id, child_context_id]
    )

    root = ContextNode(
        context_id = context_id,
        session_id = session_id,
        user_id = user_id,
        topic = "Finance",
        summary = "Financial market discussions."
    )

    child = ContextNode(
        context_id = child_context_id,
        session_id = session_id,
        user_id = user_id,
        topic = "NIFTY",
        parent_id = context_id
    )

    decision = ContextDecision(
        rewritten_query = "Explain NIFTY volatility.",
        selected_context_id = child_context_id,
        operation = ContextOperation.BRANCH,
        new_topic = "NIFTY",
        confidence = 0.95
    )

    assert user.user_id == user_id
    assert session.active_context_id == context_id
    assert child.parent_id == root.context_id
    assert decision.operation == ContextOperation.BRANCH