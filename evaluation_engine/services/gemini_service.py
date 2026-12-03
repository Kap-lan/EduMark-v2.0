import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from services.prompt_service import PromptService
from utils.json_utils import JsonUtils
from models.evaluation_result import EvaluationResult


class GeminiService:

    def __init__(self):

        load_dotenv()

        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        self.model = os.getenv("GEMINI_MODEL")

    def evaluate_answer(self, question, rubric, student_answer):

        prompt = PromptService.build_short_answer_prompt(
            question,
            rubric,
            student_answer
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        data = JsonUtils.parse_json(response.text)

        result = EvaluationResult(
            transcription=student_answer,
            score=data["score"],
            maximum_score=data["maximum_score"],
            confidence=data["confidence"],
            feedback=data["feedback"],
            missing_points=data["missing_points"]
        )

        return result

    def evaluate_image(self, image_path, question, rubric):

        if not os.path.exists(image_path):
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        prompt = PromptService.build_image_evaluation_prompt(
            question,
            rubric
        )

        with open(image_path, "rb") as image_file:
            image_bytes = image_file.read()

        response = self.client.models.generate_content(
            model=self.model,
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg"
                ),
                prompt
            ]
        )

        data = JsonUtils.parse_json(response.text)

        print("\n===== GEMINI TRANSCRIPTION =====\n")
        print(data.get("transcription", ""))
        print("\n================================\n")

        result = EvaluationResult(
            transcription=data.get("transcription", ""),
            score=data["score"],
            maximum_score=data["maximum_score"],
            confidence=data["confidence"],
            feedback=data["feedback"],
            missing_points=data["missing_points"]
        )

        return result