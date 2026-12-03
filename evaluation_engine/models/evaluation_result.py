class EvaluationResult:

    def __init__(
        self,
        transcription,
        score,
        maximum_score,
        confidence,
        feedback,
        missing_points
    ):

        self.transcription = transcription
        self.score = score
        self.maximum_score = maximum_score
        self.confidence = confidence
        self.feedback = feedback
        self.missing_points = missing_points

    def __str__(self):

        return (
            f"\n"
            f"Transcription: {self.transcription}\n"
            f"Score: {self.score}/{self.maximum_score}\n"
            f"Confidence: {self.confidence}\n"
            f"Feedback: {self.feedback}\n"
            f"Missing Points: {self.missing_points}\n"
        )