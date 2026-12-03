class PromptService:

    @staticmethod
    def build_short_answer_prompt(question, rubric, student_answer):

        prompt = f"""
You are an experienced university examination marker.

Evaluate the student's answer using the marking rubric.

Question:
{question}

Marking Rubric:
{rubric}

Student Answer:
{student_answer}

Instructions:

1. Award marks fairly.
2. Award partial marks where appropriate.
3. Ignore small spelling mistakes caused by OCR.
4. Focus on the meaning of the student's answer.
5. Compare the answer against the marking rubric.
6. Return ONLY valid JSON.

Return this format exactly:

{{
    "score": 0,
    "maximum_score": 5,
    "confidence": 0.0,
    "feedback": "",
    "missing_points": []
}}
"""

        return prompt

    @staticmethod
    def build_image_evaluation_prompt(question, rubric):

        prompt = f"""
You are an experienced university examination marker.

The attached image contains a student's handwritten answer.

First, carefully read and interpret the student's handwriting.

Then evaluate the answer according to the question and marking rubric.

Question:
{question}

Marking Rubric:
{rubric}

Instructions:

1. Transcribe the student's answer.
2. Do not invent information that is not present in the image.
3. Minor handwriting or spelling errors should not automatically lose marks.
4. Focus on the meaning of the student's answer.
5. Award partial marks where appropriate.
6. Compare the student's answer against every relevant point in the rubric.
7. Provide constructive feedback.
8. Return ONLY valid JSON.

Return exactly this structure:

{{
    "transcription": "",
    "score": 0,
    "maximum_score": 5,
    "confidence": 0.0,
    "feedback": "",
    "missing_points": []
}}
"""

        return prompt