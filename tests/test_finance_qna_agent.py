


from agents.finance_qna_agent import FinanceQnAAgent

def test_can_handle_finance_query():
    agent = FinanceQnAAgent()
    assert agent.can_handle("What is compound interest?")
    assert agent.can_handle("Explain risk vs return")
    assert not agent.can_handle("Show me fun facts about cats")



def test_finance_qna_agent_response():
    agent = FinanceQnAAgent()
    answer = agent.handle("What is inflation?", {})
    assert isinstance(answer, str)
    assert len(answer) > 0
