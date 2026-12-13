from uuid import uuid4
from app.core.supabase import get_supabase_client
from app.schemas.conversations import MessageCreate
from app.services.conversation_service import ConversationService

def main():
    supabase = get_supabase_client()
    service = ConversationService()

    session_id = uuid4()
    wrong_session_id = uuid4()
    conversation_id = None

    print("=" * 60)
    print("SHOPMATE AI - CONVERSATION SERVICE TEST")
    print("=" * 60)

    try:
        # TEST 1: Create Conversation
        print("\nTEST 1: Create Conversation")

        conversation = service.create_conversation(session_id)
        conversation_id = conversation["id"]

        print("Conversation ID:", conversation_id)
        print("Session ID:", conversation["session_id"])
        print("Success:", bool(conversation_id))

        # TEST 2: Get Conversation
        print("\nTEST 2: Get Conversation")

        retrieved_conversation = service.get_conversation(
            conversation_id=uuid4() if False else __import__(
                "uuid"
            ).UUID(conversation_id),
            session_id=session_id,
        )

        assert retrieved_conversation is not None

        print("Conversation found:", True)
        print("Success: True")

        # TEST 3: Get Conversation with Wrong Session
        print("\nTEST 3: Get Conversation with Wrong Session")

        wrong_session_result = service.get_conversation(
            conversation_id=__import__("uuid").UUID(conversation_id),
            session_id=wrong_session_id,
        )

        assert wrong_session_result is None

        print("Conversation found with wrong session:",
              wrong_session_result is not None)
        print("Success: True")

        # TEST 4: Get Conversations by Session
        print("\nTEST 4: Get Conversations by Session")

        conversations = service.get_conversations_by_session(session_id)

        assert any(
            item["id"] == conversation_id
            for item in conversations
        )

        print("Total conversations:", len(conversations))
        print("Conversation found:", True)
        print("Success: True")

        # TEST 5: Create User Message
        print("\nTEST 5: Create User Message")

        user_message = service.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="user",
                content="Saya mencari laptop untuk programming.",
                metadata={"source": "service_test"},
            )
        )

        print("Message ID:", user_message["id"])
        print("Role:", user_message["role"])
        print("Success:", user_message["role"] == "user")

        # TEST 6: Create Assistant Message
        print("\nTEST 6: Create Assistant Message")

        assistant_message = service.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content="Berikut rekomendasi laptop untuk programming.",
                metadata={"source": "service_test"},
            )
        )

        print("Message ID:", assistant_message["id"])
        print("Role:", assistant_message["role"])
        print("Success:", assistant_message["role"] == "assistant")

        # TEST 7: Get Conversation Messages
        print("\nTEST 7: Get Conversation Messages")

        messages = service.get_conversation_messages(
            conversation_id=__import__("uuid").UUID(conversation_id),
            session_id=session_id,
        )

        assert messages is not None
        assert len(messages) == 2
        assert messages[0]["role"] == "user"
        assert messages[1]["role"] == "assistant"

        print("Total messages:", len(messages))
        print("Message order:", [
            message["role"] for message in messages
        ])
        print("Success: True")

        # TEST 8: Get Messages with Wrong Session
        print("\nTEST 8: Get Messages with Wrong Session")

        wrong_session_messages = service.get_conversation_messages(
            conversation_id=__import__("uuid").UUID(conversation_id),
            session_id=wrong_session_id,
        )

        assert wrong_session_messages is None

        print("Messages accessible with wrong session:",
              wrong_session_messages is not None)
        print("Success: True")

        print("\n" + "=" * 60)
        print("ALL CONVERSATION SERVICE TESTS PASSED")
        print("=" * 60)

    finally:
        if conversation_id:
            try:
                supabase.table("conversations").delete().eq(
                    "id", conversation_id
                ).execute()

                print("\nTest data cleanup completed.")

            except Exception as error:
                print("\nWARNING: Test data cleanup failed.")
                print("Please check Supabase manually.")
                print("Error:", str(error))

if __name__ == "__main__":
    main()