class ReviewResult:

    def __init__(self, evaluation_result):

        self.evaluation_result = evaluation_result

        # Initially, the AI grade is the final grade
        self.final_score = evaluation_result.score

        self.reviewed = False
        self.override_reason = None

    def approve(self):

        self.final_score = self.evaluation_result.score
        self.reviewed = True
        self.override_reason = None

    def override(self, new_score, reason):

        if new_score < 0:
            raise ValueError("Score cannot be negative.")

        if new_score > self.evaluation_result.maximum_score:
            raise ValueError(
                "Score cannot exceed the maximum score."
            )

        self.final_score = new_score
        self.reviewed = True
        self.override_reason = reason

    def __str__(self):

        return (
            f"\n"
            f"AI Score: "
            f"{self.evaluation_result.score}/"
            f"{self.evaluation_result.maximum_score}\n"
            f"Final Score: "
            f"{self.final_score}/"
            f"{self.evaluation_result.maximum_score}\n"
            f"Reviewed: {self.reviewed}\n"
            f"Override Reason: {self.override_reason}\n"
        )