from uuid import uuid4
from app.core.supabase import get_supabase_client
from app.repositories.conversation_repository import ConversationRepository

def main():
    supabase = get_supabase_client()
    repository = ConversationRepository(supabase)

    session_id = str(uuid4())
    wrong_session_id = str(uuid4())
    conversation_id = None

    print("SHOPMATE AI - CONVERSATION REPOSITORY TEST")

    try:
        # TEST 1: Create Conversation
        print("TEST 1: Create Conversation")

        conversation = repository.create_conversation(session_id)
        conversation_id = conversation["id"]

        print("Conversation ID:", conversation_id)
        print("Session ID:", conversation["session_id"])
        print("Success:", bool(conversation_id))

        # TEST 2: Get Conversation
        print("\nTEST 2: Get Conversation")

        retrieved_conversation = repository.get_conversation(
            conversation_id=conversation_id,
            session_id=session_id,
        )

        assert retrieved_conversation is not None
        assert retrieved_conversation["id"] == conversation_id

        print("Conversation found:", True)
        print("Success: True")

        # TEST 3: Get Conversation with Wrong Session
        print("\nTEST 3: Get Conversation with Wrong Session")

        wrong_session_result = repository.get_conversation(
            conversation_id=conversation_id,
            session_id=wrong_session_id,
        )

        assert wrong_session_result is None

        print("Conversation found with wrong session:",
              wrong_session_result is not None)
        print("Success: True")

        # TEST 4: Get Conversations by Session
        print("\nTEST 4: Get Conversations by Session")

        conversations = repository.get_conversations_by_session(
            session_id=session_id
        )

        assert any(
            item["id"] == conversation_id
            for item in conversations
        )

        print("Total conversations:", len(conversations))
        print("Conversation found:", True)
        print("Success: True")

        # TEST 5: Create User Message
        print("\nTEST 5: Create User Message")

        user_message = repository.create_message(
            conversation_id=conversation_id,
            role="user",
            content="Saya mencari laptop untuk programming.",
            metadata={"source": "repository_test"},
        )

        print("Message ID:", user_message["id"])
        print("Role:", user_message["role"])
        print("Content:", user_message["content"])
        print("Success:", user_message["role"] == "user")

        # TEST 6: Create Assistant Message
        print("\nTEST 6: Create Assistant Message")

        assistant_message = repository.create_message(
            conversation_id=conversation_id,
            role="assistant",
            content="Berikut rekomendasi laptop untuk programming.",
            metadata={
                "tool_calls": 1,
                "source": "repository_test",
            },
        )

        print("Message ID:", assistant_message["id"])
        print("Role:", assistant_message["role"])
        print("Content:", assistant_message["content"])
        print("Success:", assistant_message["role"] == "assistant")

        # TEST 7: Get Messages
        print("\nTEST 7: Get Messages")

        messages = repository.get_messages(conversation_id)

        assert len(messages) == 2
        assert messages[0]["content"] == (
            "Saya mencari laptop untuk programming."
        )
        assert messages[1]["content"] == (
            "Berikut rekomendasi laptop untuk programming."
        )

        print("Total messages:", len(messages))

        for index, message in enumerate(messages, start=1):
            print(
                f"Message {index}: "
                f"{message['role']} - {message['content']}"
            )

        print("Success: True")

        print("\nALL CONVERSATION REPOSITORY TESTS PASSED")

    finally:
        # Clean up test conversation.
        # Related messages are deleted automatically through ON DELETE CASCADE.
        if conversation_id:
            try:
                supabase.table("conversations").delete().eq(
                    "id", conversation_id
                ).execute()

                print("Test data cleanup completed.")

            except Exception as error:
                print("\nWARNING: Test data cleanup failed.")
                print("Please check Supabase manually.")
                print("Error:", str(error))

if __name__ == "__main__":
    main()
