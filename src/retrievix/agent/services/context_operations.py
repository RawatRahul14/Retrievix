# === Modules ===
from uuid import UUID, uuid4

from retrievix.agent.schemas import ContextNode, Session, ContextSelection, ContextOperation


# === Context Lookup ===
def _get_context(
    context_id: UUID | None,
    contexts: list[ContextNode],
    session: Session,
    user_id: UUID
) -> ContextNode:

    if context_id is None:
        raise ValueError("A context ID is required for this operation.")

    context = next(
        (
            context for context in contexts
            if context.context_id == context_id
        ),
        None
    )

    if context is None:
        raise ValueError(f"Context '{context_id}' not found.")

    if context.session_id != session.session_id:
        raise ValueError(
            f"Context '{context_id}' does not belong to this session."
        )

    if context.user_id != user_id:
        raise ValueError(
            f"Context '{context_id}' does not belong to this user."
        )

    return context


# === Context Operations ===
def execute_context_operation(
    selection: ContextSelection,
    session: Session,
    contexts: list[ContextNode],
    user_id: UUID
) -> tuple[Session, list[ContextNode], ContextNode]:

    ## === UPDATE ===
    if selection.operation == ContextOperation.UPDATE:
        context = _get_context(
            context_id = selection.selected_context_id,
            contexts = contexts,
            session = session,
            user_id = user_id
        )

        session.active_context_id = context.context_id

    ## === SWITCH ===
    elif selection.operation == ContextOperation.SWITCH:
        context = _get_context(
            context_id = selection.selected_context_id,
            contexts = contexts,
            session = session,
            user_id = user_id
        )

        session.active_context_id = context.context_id

    ## === BRANCH ===
    elif selection.operation == ContextOperation.BRANCH:
        parent = _get_context(
            context_id = selection.selected_context_id,
            contexts = contexts,
            session = session,
            user_id = user_id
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