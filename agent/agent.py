from models import model
from tools import calculate_right_refund, get_today_date, issue_refund_ticket
from tools import get_user_purchase_history
from dotenv import load_dotenv

from langchain.agents import create_agent
from objects import Answer, PurchaseItem
from prompts import agent_system_prompt
from langgraph.checkpoint.memory import InMemorySaver

from langchain.messages import SystemMessage, HumanMessage, AIMessage

from uuid import uuid4

load_dotenv()

agent=create_agent(
    model=model,
   system_prompt=agent_system_prompt,
   tools=[calculate_right_refund, issue_refund_ticket, get_user_purchase_history, get_today_date],
   response_format=Answer,
    checkpointer=InMemorySaver()
)

def run_conversation():
    config={"configurable":{"thread_id": str(uuid4())}}

    text= "I want to return a product I bought last week. Can you help me with the refund process?"
    print(text)

    question=HumanMessage(content=text)

    conversation=True

    while conversation:
        response=agent.invoke({"messages":[question]},config=config)
        structured_response=response["structured_response"]

        print(structured_response.answer)

        conversation=structured_response.conversation

        if conversation:
            user_input=input("reply: \n")
            question=HumanMessage(content=user_input)

    print("Job is done, the conversation has ended.")




#run_conversation()