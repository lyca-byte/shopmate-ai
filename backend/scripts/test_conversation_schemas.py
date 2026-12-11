from uuid import uuid4
from pydantic import ValidationError
from app.schemas.conversations import (
    ConversationCreate,
    MessageCreate,
    ChatRequest,
)

def main():
    session_id = uuid4()
    conversation_id = uuid4()

    print("=" * 60)
    print("SHOPMATE AI - CONVERSATION SCHEMAS TEST")
    print("=" * 60)

    # TEST 1: Valid Conversation
    print("\nTEST 1: Valid Conversation")

    conversation = ConversationCreate(
        session_id=session_id,
    )

    print("Session ID:", conversation.session_id)
    print("Success: True")

    # TEST 2: Valid User Message
    print("\nTEST 2: Valid User Message")

    message = MessageCreate(
        conversation_id=conversation_id,
        role="user",
        content="  Saya mencari laptop untuk programming.  ",
    )

    print("Role:", message.role)
    print("Content:", message.content)
    print("Success: True")

    # TEST 3: Valid Assistant Message
    print("\nTEST 3: Valid Assistant Message")

    assistant_message = MessageCreate(
        conversation_id=conversation_id,
        role="assistant",
        content="Berikut rekomendasi laptop untuk Anda.",
    )

    print("Role:", assistant_message.role)
    print("Success: True")

    # TEST 4: Invalid Message Role
    print("\nTEST 4: Invalid Message Role")

    try:
        MessageCreate(
            conversation_id=conversation_id,
            role="system",
            content="Test message",
        )
        print("Success: True")
    except ValidationError as error:
        print("Success: False")
        print("Validation Error:", error.errors()[0]["msg"])

    # TEST 5: Empty Message
    print("\nTEST 5: Empty Message")

    try:
        MessageCreate(
            conversation_id=conversation_id,
            role="user",
            content="   ",
        )
        print("Success: True")
    except ValidationError as error:
        print("Success: False")
        print("Validation Error:", error.errors()[0]["msg"])

    # TEST 6: Valid Chat Request - New Conversation
    print("\nTEST 6: Valid Chat Request - New Conversation")

    chat_request = ChatRequest(
        session_id=session_id,
        conversation_id=None,
        message="Rekomendasikan laptop untuk programming.",
    )

    print("Session ID:", chat_request.session_id)
    print("Conversation ID:", chat_request.conversation_id)
    print("Message:", chat_request.message)
    print("Success: True")

    # TEST 7: Valid Chat Request - Existing Conversation
    print("\nTEST 7: Valid Chat Request - Existing Conversation")

    existing_chat_request = ChatRequest(
        session_id=session_id,
        conversation_id=conversation_id,
        message="Bagaimana dengan spesifikasi RAM-nya?",
    )

    print("Conversation ID:", existing_chat_request.conversation_id)
    print("Success: True")

    # TEST 8: Invalid Session ID
    print("\nTEST 8: Invalid Session ID")

    try:
        ChatRequest(
            session_id="invalid-uuid",
            message="Halo ShopMate AI.",
        )
        print("Success: True")
    except ValidationError as error:
        print("Success: False")
        print("Validation Error:", error.errors()[0]["msg"])

    print("\n" + "=" * 60)
    print("CONVERSATION SCHEMAS TEST COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    main()
