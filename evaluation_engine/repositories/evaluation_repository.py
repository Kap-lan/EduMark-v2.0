import os
import json
from datetime import datetime


class EvaluationRepository:

    def __init__(
        self,
        file_path
    ):

        self.file_path = file_path

        directory = os.path.dirname(
            self.file_path
        )

        if directory:

            os.makedirs(
                directory,
                exist_ok=True
            )

        if not os.path.exists(
            self.file_path
        ):

            with open(
                self.file_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    [],
                    file
                )


    # --------------------------------------------------
    # Get all evaluations
    # --------------------------------------------------

    def get_all(self):

        with open(
            self.file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)


    # --------------------------------------------------
    # Save new evaluation
    # --------------------------------------------------

    def save(
        self,
        evaluation,
        student_number,
        question,
        image_path
    ):

        # Validate student number

        if not student_number.isdigit():

            raise ValueError(
                "Student number must contain only digits."
            )


        if len(student_number) != 8:

            raise ValueError(
                "Student number must contain exactly 8 digits."
            )


        evaluations = self.get_all()


        # Internal record ID

        new_id = len(evaluations) + 1


        # Timestamp

        timestamp = datetime.now().isoformat()


        record = {

            "id": new_id,

            "student_number": student_number,

            "question": question,

            "image_path": image_path,

            "timestamp": timestamp,

            "transcription": evaluation.transcription,

            "ai_score": evaluation.score,

            "maximum_score": evaluation.maximum_score,

            "confidence": evaluation.confidence,

            "feedback": evaluation.feedback,

            "missing_points": evaluation.missing_points,

            "final_score": evaluation.score,

            "reviewed": False,

            "override_reason": None

        }


        evaluations.append(
            record
        )


        self._write_all(
            evaluations
        )


        return record


    # --------------------------------------------------
    # Approve AI grade
    # --------------------------------------------------

    def approve(
        self,
        evaluation_id
    ):

        evaluations = self.get_all()


        for evaluation in evaluations:

            if evaluation["id"] == evaluation_id:

                evaluation["final_score"] = (
                    evaluation["ai_score"]
                )


                evaluation["reviewed"] = True


                evaluation["override_reason"] = None


                self._write_all(
                    evaluations
                )


                return evaluation


        raise ValueError(
            f"Evaluation {evaluation_id} was not found."
        )


    # --------------------------------------------------
    # Override AI grade
    # --------------------------------------------------

    def override(
        self,
        evaluation_id,
        new_score,
        reason
    ):

        evaluations = self.get_all()


        for evaluation in evaluations:

            if evaluation["id"] == evaluation_id:

                if new_score < 0:

                    raise ValueError(
                        "Score cannot be negative."
                    )


                if new_score > evaluation["maximum_score"]:

                    raise ValueError(
                        "Score cannot exceed maximum score."
                    )


                evaluation["final_score"] = (
                    new_score
                )


                evaluation["reviewed"] = True


                evaluation["override_reason"] = (
                    reason
                )


                self._write_all(
                    evaluations
                )


                return evaluation


        raise ValueError(
            f"Evaluation {evaluation_id} was not found."
        )


    # --------------------------------------------------
    # Clear ALL evaluations
    # --------------------------------------------------

    def clear_all(self):

        self._write_all(
            []
        )


    # --------------------------------------------------
    # Write evaluations to JSON
    # --------------------------------------------------

    def _write_all(
        self,
        evaluations
    ):

        with open(
            self.file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                evaluations,
                file,
                indent=4
            )