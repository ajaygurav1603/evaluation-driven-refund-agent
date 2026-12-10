from pydantic import BaseModel, Field

class Answer(BaseModel):
    """
    Represents an answer to a question.
    """
    answer: str = Field(description="The answer that is needed for the user question.")
    conversation: bool = Field(description="This is as incidactor to know if the conversation  should still continue or no. If the agent has made the decision about refund this should be false  if the conversation should continue this should be true. need more thought then its true",default=True)


class PurchaseItem(BaseModel):
    """
    Represents a purchase item.
    """
    name: str = Field( description="The name of the purchased item.")
