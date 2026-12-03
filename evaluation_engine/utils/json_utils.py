import json


class JsonUtils:

    @staticmethod
    def parse_json(text):

        # Remove Markdown code fences if Gemini adds them
        text = text.replace("```json", "")
        text = text.replace("```", "")

        text = text.strip()

        try:
            return json.loads(text)

        except json.JSONDecodeError as error:

            print("\nERROR: Gemini returned invalid JSON.")
            print("\nRaw response:")
            print(text)

            raise error