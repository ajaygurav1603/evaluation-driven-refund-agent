from langchain.tools import tool
from data import users_data

from dotenv import load_dotenv

import logging

from objects import PurchaseItem
from datetime import date

load_dotenv()

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

@tool
def get_user_purchase_history(user: str) -> dict:
    """
    Retrieves the purchase history of a user based on their user ID.

    Args:
        user_id (str): The unique identifier of the user.

    Returns:
        dict: A dictionary containing the user's purchase history.
              If the user ID is not found, returns an empty dictionary.
    """

    logging.info(f"using get_user_purchase_history tool to get the purchase history of user: {user}")

    if users_data.get(user):
        return users_data[user]
    return {"status":"there was no user found"}

@tool
def calculate_right_refund(user: str, items: list[PurchaseItem]) -> str:
    """
    Calculates the refund amount for a specific item purchased by a user.

    Args:
        user_id (str): The unique identifier of the user.
        item_name (str): The name of the purchased item.

    Returns:
        str: A message indicating the refund amount or if the item is not eligible for a refund.
    """

    logging.info(f"using calculate_right_refund tool to calculate the refund amount for user: {user} and items: {items}")

    if users_data.get(user):
        total_refund = 0

        for item in items:
            if users_data[user].get(item.name):
                total_refund += users_data[user][item.name]["price"]
        return f"the value of the refund is :{total_refund}"

    return {"status":"there was no user found"}


@tool
def issue_refund_ticket(user:str,refund_amount: int) -> str:
    """
    Issues a refund ticket for a specific item purchased by a user.


    Args:
        refund_amount (int): The amount to be refunded.

    Returns:
        str: A message indicating that the refund ticket has been issued or if the item is not eligible for a refund.
    """

    logging.info(f"using issue_refund_ticekt for user:{user}")

    return f"A refund ticket with the amount {refund_amount} was issued and should be arriving soon in your bank account."

@tool
def get_today_date(user: str) -> str:
    """
    Checks the current date.

    Returns:
        str: The current date in YYYY-MM-DD format.
    """

    logging.info("using check_current_date tool to get the current date")

    return str(date.today())

'''
book=PurchaseItem(name="book")
pen=PurchaseItem(name="pen")
print(calculate_right_refund.invoke({"user":"user123","items":[book,pen]}))
print(issue_refund_ticket.invoke({"user":"user123","refund_amount":30}))
'''