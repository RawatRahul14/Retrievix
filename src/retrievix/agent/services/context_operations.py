# === Modules ===
from uuid import uuid4

from retrievix.agent.schemas import ContextNode, Session, ContextSelection, ContextOperation


# === Context Operations ===
def execute_context_operation(
    selection: ContextSelection,
    session: Session,
    contexts: list[ContextNode],
    user_id
) -> tuple[Session, list[ContextNode], ContextNode]:

    ## === UPDATE ===
    if selection.operation == ContextOperation.UPDATE:
        context = next(
            context for context in contexts
            if context.context_id == session.active_context_id
        )

    ## === SWITCH ===
    elif selection.operation == ContextOperation.SWITCH:
        context = next(
            context for context in contexts
            if context.context_id == selection.selected_context_id
        )

        session.active_context_id = context.context_id

    ## === BRANCH ===
    elif selection.operation == ContextOperation.BRANCH:
        parent = next(
            context for context in contexts
            if context.context_id == selection.selected_context_id
        )

        context = ContextNode(
            context_id = uuid4(),
            session_id = session.session_id,
            user_id = user_id,
            topic = "New Context",
            parent_id = parent.context_id
        )

        parent.children.append(context.context_id)
        contexts.append(context)
        session.context_ids.append(context.context_id)
        session.active_context_id = context.context_id

    ## === CREATE ===
    elif selection.operation == ContextOperation.CREATE:
        context = ContextNode(
            context_id = uuid4(),
            session_id = session.session_id,
            user_id = user_id,
            topic = "New Context"
        )

        contexts.append(context)
        session.context_ids.append(context.context_id)
        session.active_context_id = context.context_id

    else:
        raise ValueError(f"Unsupported context operation: {selection.operation}")

    return session, contexts, context