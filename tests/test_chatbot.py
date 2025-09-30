from pm_data_tool.chatbot import Chatbot


def test_chatbot_returns_relevant_snippets():
    records = [
        {"text": "Roadmap includes mobile app launch in Q4.", "source": "web"},
        {"text": "Users request better onboarding.", "source": "social"},
        {"text": "Team is exploring pricing experiments.", "source": "web"},
    ]

    bot = Chatbot.from_records(records)
    answer = bot.ask("When is the mobile app launching?", top_k=1)

    assert "mobile app" in answer.lower()
    assert "Q4" in answer
    assert len(bot.history) == 2


def test_chatbot_rejects_empty_question(records=None):
    bot = Chatbot.from_records([{"text": "Sample"}])
    try:
        bot.ask("   ")
    except ValueError:
        assert True
    else:
        assert False, "Expected ValueError for empty question"
