
# === Modules ===
from uuid import uuid4

from retrievix.agent.services.context_operations import execute_context_operation
from retrievix.agent.schemas import ContextNode, Session, ContextSelection, ContextOperation


# === Mock Contexts ===
user_id = uuid4()
session_id = uuid4()

active_context = ContextNode(
    context_id = uuid4(),
    session_id = session_id,
    user_id = user_id,
    topic = "Machine Learning",
    summary = "Discussing regression and classification."
)

target_context = ContextNode(
    context_id = uuid4(),
    session_id = session_id,
    user_id = user_id,
    topic = "Linked Lists",
    summary = "Discussing linked list operations."
)

# === Test Context Operations ===
def main():

    # === UPDATE ===
    session = Session(
        session_id = session_id,
        user_id = user_id,
        active_context_id = active_context.context_id,
        context_ids = [active_context.context_id]
    )

    contexts = [active_context]

    selection = ContextSelection(
        operation = ContextOperation.UPDATE,
        selected_context_id = active_context.context_id,
        confidence = 0.95,
        reasoning = "Continue active context."
    )

    session, contexts, context = execute_context_operation(
        selection, session, contexts, user_id
    )

    assert context.context_id == active_context.context_id
    print("UPDATE passed!")

    # === SWITCH ===
    session = Session(
        session_id = session_id,
        user_id = user_id,
        active_context_id = active_context.context_id,
        context_ids = [active_context.context_id, target_context.context_id]
    )

    contexts = [active_context, target_context]

    selection = ContextSelection(
        operation = ContextOperation.SWITCH,
        selected_context_id = target_context.context_id,
        confidence = 0.95,
        reasoning = "Return to Linked Lists."
    )

    session, contexts, context = execute_context_operation(
        selection, session, contexts, user_id
    )

    assert session.active_context_id == target_context.context_id
    assert context.context_id == target_context.context_id
    print("SWITCH passed!")

    # === BRANCH ===
    session = Session(
        session_id = session_id,
        user_id = user_id,
        active_context_id = active_context.context_id,
        context_ids = [active_context.context_id]
    )

    contexts = [active_context]

    selection = ContextSelection(
        operation = ContextOperation.BRANCH,
        selected_context_id = active_context.context_id,
        confidence = 0.95,
        reasoning = "Create a related subtopic."
    )

    session, contexts, context = execute_context_operation(
        selection, session, contexts, user_id
    )

    assert context.parent_id == active_context.context_id
    assert context.context_id in active_context.children
    assert context.context_id in session.context_ids
    assert session.active_context_id == context.context_id
    print("BRANCH passed!")

    # === CREATE ===
    session = Session(
        session_id = session_id,
        user_id = user_id
    )

    contexts = []

    selection = ContextSelection(
        operation = ContextOperation.CREATE,
        selected_context_id = None,
        confidence = 0.95,
        reasoning = "Create an unrelated root context."
    )

    session, contexts, context = execute_context_operation(selection, session, contexts, user_id)

    assert context.parent_id is None
    assert context.context_id in session.context_ids
    assert session.active_context_id == context.context_id
    assert len(contexts) == 1
    print("CREATE passed!")
    print("\nAll context operation tests passed!")

if __name__ == "__main__":
    main()