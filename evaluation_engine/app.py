from models.evaluation_job import EvaluationJob
from core.workflow import Workflow


job = EvaluationJob(
    image_path="test_script.jpeg",

    question="What is RAM?",

    rubric="""
    Temporary memory: 2 marks
    Stores data and programs currently being used: 2 marks
    RAM is volatile memory: 1 mark
    """,
    student_number="12345678"
)


workflow = Workflow()

review = workflow.evaluate(job)


print("\n===== AI EVALUATION =====\n")
print(review.evaluation_result)


print("\n===== LECTURER REVIEW =====\n")

print(
    f"AI Score: "
    f"{review.evaluation_result.score}/"
    f"{review.evaluation_result.maximum_score}"
)


# Simulate lecturer approving the AI grade
print("\n===== AI EVALUATION =====\n")
print(review.evaluation_result)


print("\n===== LECTURER REVIEW =====\n")

print(
    f"AI Score: "
    f"{review.evaluation_result.score}/"
    f"{review.evaluation_result.maximum_score}"
)


review.override(
    new_score=5,
    reason="Lecturer determined that the student's answer demonstrated sufficient understanding."
)

print("\n===== AFTER LECTURER OVERRIDE =====\n")
print(review)