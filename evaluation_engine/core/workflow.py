import os

from services.gemini_service import GeminiService
from models.evaluation_job import EvaluationJob
from models.review_result import ReviewResult
from repositories.evaluation_repository import EvaluationRepository


class Workflow:

    def __init__(self):

        self.gemini = GeminiService()

        project_root = os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )

        data_file = os.path.join(
            project_root,
            "data",
            "evaluations.json"
        )

        self.repository = EvaluationRepository(
            data_file
        )


    def evaluate(self, job):

        evaluation_result = self.gemini.evaluate_image(
            job.image_path,
            job.question,
            job.rubric
        )


        saved_record = self.repository.save(
            evaluation_result,
            job.student_number,
            job.question,
            job.image_path
        )


        review_result = ReviewResult(
            evaluation_result
        )


        review_result.evaluation_id = (
            saved_record["id"]
        )


        review_result.student_number = (
            saved_record["student_number"]
        )


        return review_result