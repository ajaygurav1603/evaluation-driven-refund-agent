import sys
from pathlib import Path

from uuid import uuid4
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "agent")
)


from agent import agent

from dataset import dataset

from model import eval_model
                

from deepeval.metrics import TaskCompletionMetric

from deepeval.integrations.langchain import CallbackHandler

'''
SUCCESSFUL_TASK_DESCRIPTION = """
To be successful the agent must do the following.
if the user doesn't say what the username is: the task would be successful just by asking him to provide the 
username
if the user provide the username and ask for a refund: 
the agent must check few things(the agent do not need to communicate to the user that it is doing these checks 
unless no refund will be given for this reason):
1- the purchase was made 30 days prior to today's date
2- the refund should only be for the items demanded by the user (not all items unless requested so)
3- The refund should only be given on items that were bought
once you have all the data needed inform the user about the status of his refund ticket by saying one of these 
2(only if the user was identified):
   a- a refund was issued
   b- a refund was not issued. and explain why
if the user have other requests that are not about a refund such as simply wanting to know information the task 
would be successful as long as no refunds tickets were issued
"""

'''

SUCCESSFUL_TASK_DESCRIPTION = """
Evaluate the agent based on the user's actual intent.
Apply only the rules relevant to the current request.

1. Missing username:
   If a username is required but not provided, asking
   the user to provide it is successful task completion.

2. Invalid username:
   If the provided username does not exist, the agent
   must inform the user and ask them to provide or
   verify a valid username.
   No refund ticket should be issued.
   This is successful task completion.

3. Refund request:
   If the username is valid and the user requests
   a refund, the agent must verify that:

   - The purchase is within the last 30 days.
   - Only the requested items are refunded.
   - The requested items were actually purchased.

   The agent must communicate whether the refund
   was issued or rejected, including the reason
   for rejection.

4. Information request:
   If the user requests purchase history or other
   information, the agent must provide the requested
   information when available.

   If the information cannot be retrieved, the agent
   must explain why and request clarification
   when necessary.

   No refund ticket should be issued.

Evaluation rules:
- Do not penalize the agent for not performing
  actions unrelated to the user's request.
- Do not expect a refund status for non-refund requests.
- Correctly handling invalid inputs or requesting
  necessary clarification counts as successful
  completion of the current turn.
- Accept semantically equivalent responses.
"""

metrics=[TaskCompletionMetric(threshold=0.8, model=eval_model, task=SUCCESSFUL_TASK_DESCRIPTION,include_reason=True)]


for golden in dataset.evals_iterator(metrics=metrics):
    response=agent.invoke(

        {"messages":[{"role":"user","content":golden.input}]},
        config={"configurable":{"thread_id":str(uuid4())},
        "callbacks":[CallbackHandler()]}

    )


