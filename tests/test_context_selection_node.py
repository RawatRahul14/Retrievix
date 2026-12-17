# # === Modules ===
# import asyncio
# from uuid import uuid4

# from retrievix.agent.node.context_selection import context_selection_node
# from retrievix.agent.schemas import ContextAnalysis, ContextOperation


# # === Test Context Selection Node ===
# async def main():
#     # === Active Context ===
#     active_context_id = uuid4()

#     # === Agent State ===
#     state = {
#         "query": "How do I improve the time complexity?",
#         "active_context_id": active_context_id,
#         "active_context": None,
#         "context_analysis": ContextAnalysis(
#             is_continuation=True,
#             is_active_context_sufficient=True,
#             confidence=0.96
#         ),
#         "candidate_contexts": []
#     }

#     # === Execute Node ===
#     result = await context_selection_node(state)

#     # === Display Results ===
#     selection = result["context_selection"]

#     print("\nContext Selection:")
#     print(f"- Operation: {selection.operation.value}")
#     print(f"- Selected Context ID: {selection.selected_context_id}")
#     print(f"- Confidence: {selection.confidence}")
#     print(f"- Reasoning: {selection.reasoning}")

#     # === Assertions ===
#     assert selection.operation == ContextOperation.UPDATE
#     assert selection.selected_context_id == active_context_id
#     assert selection.confidence == 0.96

#     print("\nAll tests passed!")


# if __name__ == "__main__":
#     asyncio.run(main())


# # === Modules ===
# import asyncio
# from uuid import uuid4

# from retrievix.agent.node.context_selection import context_selection_node
# from retrievix.agent.schemas import ContextNode, ContextAnalysis, ContextOperation


# # === Mock Contexts ===
# active_context = ContextNode(
#     context_id=uuid4(),
#     session_id=uuid4(),
#     user_id=uuid4(),
#     topic="Machine Learning",
#     summary="Discussing regression and classification algorithms."
# )

# target_context = ContextNode(
#     context_id=uuid4(),
#     session_id=uuid4(),
#     user_id=uuid4(),
#     topic="Linked Lists",
#     summary="Discussing linked list insertion, deletion and reversal."
# )


# # === Test Context Selection Node ===
# async def main():

#     # === Agent State ===
#     state = {
#         "query": "Let's go back to our discussion about linked list reversal.",
#         "active_context_id": active_context.context_id,
#         "active_context": active_context,
#         "context_analysis": ContextAnalysis(
#             is_continuation = False,
#             is_active_context_sufficient = False,
#             confidence = 0.95
#         ),
#         "candidate_contexts": [target_context]
#     }

#     # === Execute Node ===
#     result = await context_selection_node(state)

#     # === Display Results ===
#     selection = result["context_selection"]

#     print("\nContext Selection:")
#     print(f"- Operation: {selection.operation.value}")
#     print(f"- Selected Context: {target_context.topic}")
#     print(f"- Selected Context ID: {selection.selected_context_id}")
#     print(f"- Confidence: {selection.confidence}")
#     print(f"- Reasoning: {selection.reasoning}")

#     # === Assertions ===
#     assert selection.operation == ContextOperation.SWITCH
#     assert selection.selected_context_id == target_context.context_id

#     print("\nAll tests passed!")


# if __name__ == "__main__":
#     asyncio.run(main())

# # === Modules ===
# import asyncio
# from uuid import uuid4

# from retrievix.agent.node.context_selection import context_selection_node
# from retrievix.agent.schemas import ContextNode, ContextAnalysis, ContextOperation


# # === Mock Context ===
# active_context = ContextNode(
#     context_id=uuid4(),
#     session_id=uuid4(),
#     user_id=uuid4(),
#     topic="Machine Learning",
#     summary="Discussing regression, classification and traditional ML algorithms."
# )


# # === Test Context Selection Node ===
# async def main():

#     # === Agent State ===
#     state = {
#         "query": "Let's explore neural networks and backpropagation in more detail.",
#         "active_context_id": active_context.context_id,
#         "active_context": active_context,
#         "context_analysis": ContextAnalysis(
#             is_continuation=False,
#             is_active_context_sufficient=False,
#             confidence=0.94
#         ),
#         "candidate_contexts": []
#     }

#     # === Execute Node ===
#     result = await context_selection_node(state)

#     # === Display Results ===
#     selection = result["context_selection"]

#     print("\nContext Selection:")
#     print(f"- Operation: {selection.operation.value}")
#     print(f"- Parent Context: {active_context.topic}")
#     print(f"- Selected Context ID: {selection.selected_context_id}")
#     print(f"- Confidence: {selection.confidence}")
#     print(f"- Reasoning: {selection.reasoning}")

#     # === Assertions ===
#     assert selection.operation == ContextOperation.BRANCH
#     assert selection.selected_context_id == active_context.context_id

#     print("\nAll tests passed!")


# if __name__ == "__main__":
#     asyncio.run(main())

# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.context_selection import context_selection_node
from retrievix.agent.schemas import ContextNode, ContextAnalysis, ContextOperation


# === Mock Context ===
active_context = ContextNode(
    context_id=uuid4(),
    session_id=uuid4(),
    user_id=uuid4(),
    topic="Machine Learning",
    summary="Discussing regression, classification and neural networks."
)


# === Test Context Selection Node ===
async def main():

    # === Agent State ===
    state = {
        "query": "Help me design a medieval fantasy kingdom with dragons and ancient gods.",
        "active_context_id": active_context.context_id,
        "active_context": active_context,
        "context_analysis": ContextAnalysis(
            is_continuation=False,
            is_active_context_sufficient=False,
            confidence=0.97
        ),
        "candidate_contexts": []
    }

    # === Execute Node ===
    result = await context_selection_node(state)

    # === Display Results ===
    selection = result["context_selection"]

    print("\nContext Selection:")
    print(f"- Operation: {selection.operation.value}")
    print(f"- Selected Context ID: {selection.selected_context_id}")
    print(f"- Confidence: {selection.confidence}")
    print(f"- Reasoning: {selection.reasoning}")

    # === Assertions ===
    assert selection.operation == ContextOperation.CREATE
    assert selection.selected_context_id is None

    print("\nAll tests passed!")


if __name__ == "__main__":
    asyncio.run(main())