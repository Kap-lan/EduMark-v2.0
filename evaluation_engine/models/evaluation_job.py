class EvaluationJob:

    def __init__(
        self,
        image_path,
        question,
        rubric,
        student_number
    ):

        self.image_path = image_path
        self.question = question
        self.rubric = rubric
        self.student_number = student_number