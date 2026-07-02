def check_correct(answer, expected_answer=None):
    """
    Very simple correctness check: does the expected answer
    appear somewhere in the model's answer (case-insensitive)?

    Returns:
    - True/False if expected_answer was provided
    - None if no expected_answer was given (ungraded task)
    """
    if expected_answer is None:
        return None

    return expected_answer.lower() in answer.lower()