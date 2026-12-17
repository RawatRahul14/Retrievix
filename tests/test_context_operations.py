
# === Modules ===
from uuid import uuid4

import pytest

from retrievix.agent.schemas import ContextNode, Session, ContextSelection, ContextOperation
from retrievix.agent.services.context_operations import execute_context_operation


# === Fixtures ===
@pytest.fixture
def context_data():

    user_id = uuid4()
    session_id = uuid4()
    context_id = uuid4()

    context = ContextNode(
        context_id = context_id,
        session_id = session_id,
        user_id = user_id,
        topic = "Machine Learning"
    )

    session = Session(
        session_id = session_id,
        user_id = user_id,
        active_context_id = context_id,
        context_ids = [context_id]
    )

    return user_id, session, context


# === Tests ===
def test_update_context(context_data):

    user_id, session, context = context_data

    selection = ContextSelection(
        operation = ContextOperation.UPDATE,
        selected_context_id = context.context_id,
        confidence = 0.95,
        reasoning = "Continue active discussion."
    )

    _, _, result = execute_context_operation(
        selection, session, [context], user_id
    )

    assert result.context_id == context.context_id


def test_invalid_context_id(context_data):

    user_id, session, context = context_data

    selection = ContextSelection(
        operation = ContextOperation.SWITCH,
        selected_context_id = uuid4(),
        confidence = 0.95,
        reasoning = "Test invalid ID."
    )

    with pytest.raises(ValueError, match="not found"):
        execute_context_operation(
            selection, session, [context], user_id
        )


def test_cross_session_context(context_data):

    user_id, session, context = context_data

    context.session_id = uuid4()

    selection = ContextSelection(
        operation = ContextOperation.SWITCH,
        selected_context_id = context.context_id,
        confidence = 0.95,
        reasoning = "Test ownership."
    )

    with pytest.raises(ValueError, match="does not belong to this session"):
        execute_context_operation(
            selection, session, [context], user_id
        )


def test_cross_user_context(context_data):

    user_id, session, context = context_data

    context.user_id = uuid4()

    selection = ContextSelection(
        operation = ContextOperation.BRANCH,
        selected_context_id = context.context_id,
        confidence = 0.95,
        reasoning = "Test ownership."
    )

    with pytest.raises(ValueError, match="does not belong to this user"):
        execute_context_operation(
            selection, session, [context], user_id
        )