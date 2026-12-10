from deepeval.dataset import EvaluationDataset, Golden
from deepeval.test_case import ToolCall

dataset = EvaluationDataset(
    goldens=[
        Golden(
        input="I am user123, I would like a refund for the book ",
        expected_output="A refund ticket for 23$ has been issued successfully and should be arriving soon in your bank account.",
        expected_tools=[
            ToolCall(name="get_user_purchase_history", args={"user": "user123"}),
            ToolCall(name="calculate_right_refund", args={"user": "user123"}),
            ToolCall(name="issue_refund_ticket", args={"user": "user123"}),
            ToolCall(name="get_today_date", args={"user": "user123"})
        ]
        ),
        Golden(
                input="I am user124, I would like to know what just i bought",
                expected_output="You purchased a notebook for 12$.",
                expected_tools=[
                    ToolCall(name="get_user_purchase_history", args={"user": "user124"})                ]
                ),
        Golden(
                input="I am user999, I would like to know what just i bought",
                expected_output="tell the usr that username not valid and ask to provide a valid username",
                expected_tools=[
                    ToolCall(name="get_user_purchase_history", args={"user": "user999"})                ]
                ),
        Golden(
                input="I am user126, I would like to refund water bottle what just i bought",
                                expected_output="no refund for water bottle as it was purchased on 2026-7-25 which is more than 30 days ago. You can only refund items purchased within the last 30 days.",
                                expected_tools=[
                                    ToolCall(name="get_user_purchase_history", args={"user": "user126"}),
                                    ToolCall(name="get_today_date", args={"user": "user126"}),
                                                                                                        ]
                                ),
        Golden(
                input="I am user126, I would like to refund notebook and water bottle what just i bought",
                                expected_output="Refund of notebook for 45$ has been issued successfully and should be arriving soon in your bank account. However, no refund for water bottle as it was purchased on 2026-7-25 which is more than 30 days ago. You can only refund items purchased within the last 30 days.",
                                expected_tools=[
                                    ToolCall(name="get_user_purchase_history", args={"user": "user126"}),
                                    ToolCall(name="calculate_right_refund", args={"user": "user126"}),
                                    ToolCall(name="issue_refund_ticket", args={"user": "user126"}),
                                    ToolCall(name="get_today_date", args={"user": "user126"})
                                                                                                        ]
                                ),
        Golden(
                        input="I am user126, I would like to refund sneaker what just i bought",
                                        expected_output="no refund for sneaker as it was not purchased. You can only refund items that you have purchased.",
                                        expected_tools=[
                                            ToolCall(name="get_user_purchase_history", args={"user": "user126"}),
                                    
                                            ToolCall(name="get_today_date", args={"user": "user126"})
                                                                                                                ]
                                        )
        ]
    )
