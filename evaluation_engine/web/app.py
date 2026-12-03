import os
import sys
import time

from flask import Flask, render_template, request


# ==========================================================
# PROJECT PATH
# ==========================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(
    0,
    PROJECT_ROOT
)


# ==========================================================
# EDU MARK IMPORTS
# ==========================================================

from models.evaluation_job import EvaluationJob
from core.workflow import Workflow
from services.pdf_service import PDFService


# ==========================================================
# FLASK
# ==========================================================

app = Flask(__name__)
app.secret_key = "edumark-development-key"

camera_context = {
    "student_number": None,
    "rubric": None,
    "question": None
}


# ==========================================================
# UPLOAD FOLDER
# ==========================================================

UPLOAD_FOLDER = os.path.join(
    PROJECT_ROOT,
    "web",
    "uploads"
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# ==========================================================
# HOME PAGE
# ==========================================================

@app.route("/")
def index():

    return render_template(
        "index.html"
    )

@app.route(
    "/camera_prepare",
    methods=["GET", "POST"]
)
def camera_prepare():

    if request.method == "POST":

        student_number = request.form.get(
            "student_number",
            ""
        ).strip()

        rubric_pdf = request.files.get(
            "rubric_pdf"
        )


        # ----------------------------------------------
        # Validate student number
        # ----------------------------------------------

        if not student_number.isdigit():

            return (
                "Student number must contain only digits.",
                400
            )


        if len(student_number) != 8:

            return (
                "Student number must contain exactly 8 digits.",
                400
            )


        # ----------------------------------------------
        # Validate rubric
        # ----------------------------------------------

        if (
            rubric_pdf is None
            or rubric_pdf.filename == ""
        ):

            return (
                "Please select a rubric PDF.",
                400
            )


        if not rubric_pdf.filename.lower().endswith(
            ".pdf"
        ):

            return (
                "Rubric must be a PDF file.",
                400
            )


        # ----------------------------------------------
        # Save rubric
        # ----------------------------------------------

        rubric_filename = (
            "camera_rubric.pdf"
        )


        rubric_path = os.path.join(
            UPLOAD_FOLDER,
            rubric_filename
        )


        rubric_pdf.save(
            rubric_path
        )


        # ----------------------------------------------
        # Extract rubric text
        # ----------------------------------------------

        try:

            rubric = PDFService.extract_text(
                rubric_path
            )

        except Exception as error:

            return (
                f"Could not read rubric PDF: {error}",
                400
            )


        if not rubric.strip():

            return (
                "The rubric PDF contains no readable text.",
                400
            )


        # ----------------------------------------------
        # Store camera context
        # ----------------------------------------------

        camera_context["student_number"] = (
            student_number
        )

        camera_context["rubric"] = (
            rubric
        )

        # The rubric contains the question.
        camera_context["question"] = (
            rubric
        )


        print()
        print("================================")
        print("CAMERA EVALUATION PREPARED")
        print("================================")
        print(
            f"Student: {student_number}"
        )
        print(
            "Rubric loaded successfully."
        )
        print(
            "Waiting for ESP32-CAM..."
        )
        print("================================")
        print()


        return render_template(
            "camera_ready.html",
            student_number=student_number
        )


    return render_template(
        "camera_ready.html",
        #student_number=student_number
    )
    

# ==========================================================
# ESP32-CAM UPLOAD
# ==========================================================

@app.route(
    "/camera_upload",
    methods=["POST"]
)
def camera_upload():

    # ------------------------------------------------------
    # Make sure a camera evaluation has been prepared
    # ------------------------------------------------------

    if (
        camera_context["student_number"] is None
        or camera_context["rubric"] is None
    ):

        return (
            "No camera evaluation has been prepared. "
            "Open /camera_prepare first.",
            400
        )


    # ------------------------------------------------------
    # Receive raw JPEG
    # ------------------------------------------------------

    image_data = request.data


    if not image_data:

        return (
            "No image data received.",
            400
        )


    # ------------------------------------------------------
    # Validate JPEG
    # ------------------------------------------------------

    if not image_data.startswith(
        b"\xff\xd8"
    ):

        return (
            "Received data is not a valid JPEG.",
            400
        )


    # ------------------------------------------------------
    # Student information
    # ------------------------------------------------------

    student_number = (
        camera_context["student_number"]
    )

    rubric = (
        camera_context["rubric"]
    )

    question = (
        camera_context["question"]
    )


    # ------------------------------------------------------
    # Save camera image
    # ------------------------------------------------------

    filename = (
        "camera_"
        + student_number
        + "_"
        + str(int(time.time()))
        + ".jpg"
    )


    image_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )


    try:

        with open(
            image_path,
            "wb"
        ) as file:

            file.write(
                image_data
            )

    except Exception as error:

        print(
            f"Failed to save camera image: {error}"
        )

        return (
            "Failed to save camera image.",
            500
        )


    print()
    print("================================")
    print("CAMERA IMAGE RECEIVED")
    print("================================")
    print(
        f"Student: {student_number}"
    )
    print(
        f"Image: {filename}"
    )
    print(
        f"Image size: {len(image_data)} bytes"
    )
    print(
        "Starting evaluation..."
    )
    print("================================")
    print()


    # ------------------------------------------------------
    # Create EvaluationJob
    # ------------------------------------------------------

    job = EvaluationJob(

        image_path=image_path,

        question=question,

        rubric=rubric,

        student_number=student_number

    )


    # ------------------------------------------------------
    # Run existing evaluation workflow
    # ------------------------------------------------------

    try:

        workflow = Workflow()

        review = workflow.evaluate(
            job
        )

    except Exception as error:

        print()
        print("================================")
        print("CAMERA EVALUATION FAILED")
        print("================================")
        print(error)
        print("================================")
        print()


        return (
            f"Evaluation failed: {error}",
            500
        )


    # ------------------------------------------------------
    # Get evaluation result
    # ------------------------------------------------------

    evaluation = (
        review.evaluation_result
    )


    # ------------------------------------------------------
    # Clear camera context
    #
    # This prevents accidentally assigning the next
    # photograph to the previous student.
    # ------------------------------------------------------

    camera_context["student_number"] = None

    camera_context["rubric"] = None

    camera_context["question"] = None


    # ------------------------------------------------------
    # Success
    # ------------------------------------------------------

    print()
    print("================================")
    print("CAMERA EVALUATION COMPLETE")
    print("================================")
    print(
        f"Student: {student_number}"
    )
    print(
        f"Score: "
        f"{evaluation.score}/"
        f"{evaluation.maximum_score}"
    )
    print("================================")
    print()


    # ------------------------------------------------------
    # Missing points
    # ------------------------------------------------------

    missing_points_html = "".join(

        f"<li>{point}</li>"

        for point in evaluation.missing_points

    )


    # ------------------------------------------------------
    # Result page
    # ------------------------------------------------------

    return f"""
<!DOCTYPE html>

<html>

<head>

    <title>
        EduMark - Camera Evaluation
    </title>


    <style>

        body {{

            font-family: Arial, sans-serif;

            max-width: 900px;

            margin: 40px auto;

            padding: 20px;

        }}


        .card {{

            border: 1px solid #ddd;

            border-radius: 10px;

            padding: 25px;

            margin-bottom: 20px;

        }}


        .score {{

            font-size: 36px;

            font-weight: bold;

        }}

    </style>

</head>


<body>


    <h1>
        Camera Evaluation Complete
    </h1>


    <div class="card">

        <h2>
            Student
        </h2>


        <p>

            Student Number:

            <strong>
                {student_number}
            </strong>

        </p>

    </div>


    <div class="card">

        <h2>
            AI Score
        </h2>


        <p class="score">

            {evaluation.score}

            /

            {evaluation.maximum_score}

        </p>


        <p>

            Confidence:

            {evaluation.confidence * 100:.0f}%

        </p>

    </div>


    <div class="card">

        <h2>
            Transcription
        </h2>


        <p>

            {evaluation.transcription}

        </p>

    </div>


    <div class="card">

        <h2>
            Feedback
        </h2>


        <p>

            {evaluation.feedback}

        </p>

    </div>


    <div class="card">

        <h2>
            Missing Points
        </h2>


        <ul>

            {missing_points_html}

        </ul>

    </div>


    <div class="card">

        <h2>
            Lecturer Review
        </h2>


        <form
            action="/approve"
            method="POST"
        >

            <input
                type="hidden"
                name="evaluation_id"
                value="{review.evaluation_id}"
            >


            <button type="submit">

                Approve AI Grade

            </button>

        </form>


        <br>


        <a href="/dashboard">

            Go to Dashboard

        </a>

    </div>


</body>

</html>
"""


# ==========================================================
# EVALUATE ANSWER
# ==========================================================

@app.route(
    "/evaluate",
    methods=["POST"]
)
def evaluate():

    # ------------------------------------------------------
    # Answer image
    # ------------------------------------------------------

    image = request.files.get(
        "answer_image"
    )


    if image is None or image.filename == "":

        return (
            "No answer image was uploaded.",
            400
        )


    # ------------------------------------------------------
    # Rubric PDF
    # ------------------------------------------------------

    rubric_pdf = request.files.get(
        "rubric_pdf"
    )


    if (
        rubric_pdf is None
        or rubric_pdf.filename == ""
    ):

        return (
            "No rubric PDF was uploaded.",
            400
        )


    # ------------------------------------------------------
    # Student number
    # ------------------------------------------------------

    student_number = request.form.get(
        "student_number",
        ""
    ).strip()


    # ------------------------------------------------------
    # Validate student number
    # ------------------------------------------------------

    if not student_number.isdigit():

        return (
            "Student number must contain only digits.",
            400
        )


    if len(student_number) != 8:

        return (
            "Student number must contain exactly 8 digits.",
            400
        )


    # ------------------------------------------------------
    # Validate rubric
    # ------------------------------------------------------

    if not rubric_pdf.filename.lower().endswith(
        ".pdf"
    ):

        return (
            "Rubric must be a PDF file.",
            400
        )


    # ------------------------------------------------------
    # Save answer image
    # ------------------------------------------------------

    image_path = os.path.join(
        UPLOAD_FOLDER,
        image.filename
    )


    image.save(
        image_path
    )


    # ------------------------------------------------------
    # Save rubric PDF
    # ------------------------------------------------------

    rubric_path = os.path.join(
        UPLOAD_FOLDER,
        rubric_pdf.filename
    )


    rubric_pdf.save(
        rubric_path
    )


    # ------------------------------------------------------
    # Extract rubric text
    # ------------------------------------------------------

    try:

        rubric = PDFService.extract_text(
            rubric_path
        )

    except Exception as error:

        return (
            f"Could not read rubric PDF: {error}",
            400
        )


    if not rubric.strip():

        return (
            "The rubric PDF did not contain readable text.",
            400
        )


    # ------------------------------------------------------
    # Create evaluation job
    #
    # The rubric contains the question.
    # ------------------------------------------------------

    job = EvaluationJob(

        image_path=image_path,

        question=rubric,

        rubric=rubric,

        student_number=student_number

    )


    # ------------------------------------------------------
    # Run workflow
    # ------------------------------------------------------

    workflow = Workflow()


    review = workflow.evaluate(
        job
    )


    evaluation = (
        review.evaluation_result
    )


    # ------------------------------------------------------
    # Missing points
    # ------------------------------------------------------

    missing_points_html = "".join(

        f"<li>{point}</li>"

        for point in evaluation.missing_points

    )


    # ------------------------------------------------------
    # Evaluation result page
    # ------------------------------------------------------

    return f"""
<!DOCTYPE html>

<html>

<head>

    <title>
        EduMark - Evaluation Result
    </title>


    <style>

        body {{

            font-family: Arial, sans-serif;

            max-width: 900px;

            margin: 40px auto;

            padding: 20px;

        }}


        .card {{

            border: 1px solid #ddd;

            border-radius: 10px;

            padding: 25px;

            margin-bottom: 20px;

        }}


        .score {{

            font-size: 32px;

            font-weight: bold;

        }}


        .confidence {{

            font-size: 18px;

        }}


        button {{

            padding: 10px 20px;

            margin: 5px 0;

            cursor: pointer;

        }}


        .override-box {{

            margin-top: 20px;

            padding: 20px;

            border: 1px solid #ddd;

            border-radius: 10px;

        }}


        textarea {{

            width: 100%;

            box-sizing: border-box;

            padding: 10px;

        }}


        input[type="number"] {{

            padding: 8px;

        }}

    </style>

</head>


<body>


    <h1>
        EduMark Evaluation Result
    </h1>


    <div class="card">

        <h2>
            Student
        </h2>


        <p>

            Student Number:

            <strong>
                {student_number}
            </strong>

        </p>

    </div>


    <div class="card">

        <h2>
            Rubric Extracted From PDF
        </h2>


        <pre style="
            white-space: pre-wrap;
            font-family: Arial, sans-serif;
        ">{rubric}</pre>

    </div>


    <div class="card">

        <h2>
            Student Answer
        </h2>


        <p>
            {evaluation.transcription}
        </p>

    </div>


    <div class="card">

        <h2>
            AI Evaluation
        </h2>


        <p class="score">

            {evaluation.score}

            /

            {evaluation.maximum_score}

        </p>


        <p class="confidence">

            Confidence:

            {evaluation.confidence * 100:.0f}%

        </p>

    </div>


    <div class="card">

        <h2>
            Feedback
        </h2>


        <p>

            {evaluation.feedback}

        </p>

    </div>


    <div class="card">

        <h2>
            Missing Points
        </h2>


        <ul>

            {missing_points_html}

        </ul>

    </div>


    <div class="card">

        <h2>
            Lecturer Review
        </h2>


        <p>

            AI recommends:

            <strong>

                {evaluation.score}

                /

                {evaluation.maximum_score}

            </strong>

        </p>


        <form
            action="/approve"
            method="POST"
        >

            <input
                type="hidden"
                name="evaluation_id"
                value="{review.evaluation_id}"
            >


            <button type="submit">

                Approve AI Grade

            </button>

        </form>


        <div class="override-box">

            <h3>
                Override Grade
            </h3>


            <form
                action="/submit_override"
                method="POST"
            >

                <input
                    type="hidden"
                    name="evaluation_id"
                    value="{review.evaluation_id}"
                >


                <input
                    type="hidden"
                    name="maximum_score"
                    value="{evaluation.maximum_score}"
                >


                <p>

                    <label>
                        New Score:
                    </label>

                    <br>


                    <input
                        type="number"
                        name="new_score"
                        min="0"
                        max="{evaluation.maximum_score}"
                        step="1"
                        required
                    >

                </p>


                <p>

                    <label>
                        Reason for override:
                    </label>

                    <br>


                    <textarea
                        name="reason"
                        rows="5"
                        required
                    ></textarea>

                </p>


                <button type="submit">

                    Submit Override

                </button>

            </form>

        </div>

    </div>


    <br>


    <a href="/">
        Evaluate another answer
    </a>


    <br><br>


    <a href="/dashboard">
        Lecturer Dashboard
    </a>


</body>

</html>
"""


# ==========================================================
# APPROVE AI GRADE
# ==========================================================

@app.route(
    "/approve",
    methods=["POST"]
)
def approve():

    evaluation_id = request.form.get(
        "evaluation_id"
    )


    if not evaluation_id:

        return (
            "Evaluation ID is required.",
            400
        )


    try:

        evaluation_id = int(
            evaluation_id
        )

    except ValueError:

        return (
            "Invalid evaluation ID.",
            400
        )


    workflow = Workflow()


    saved_record = (
        workflow.repository.approve(
            evaluation_id
        )
    )


    return f"""
<!DOCTYPE html>

<html>

<head>

    <title>
        EduMark - Grade Approved
    </title>

</head>

<body>

    <h1>
        Grade Approved
    </h1>


    <p>
        The lecturer approved the AI-generated grade.
    </p>


    <h2>

        Final Score:

        {saved_record["final_score"]}

        /

        {saved_record["maximum_score"]}

    </h2>


    <p>

        Student Number:

        {saved_record.get(
            "student_number",
            "Unknown"
        )}

    </p>


    <br>


    <a href="/">
        Evaluate another answer
    </a>


    <br><br>


    <a href="/dashboard">
        Lecturer Dashboard
    </a>

</body>

</html>
"""


# ==========================================================
# SUBMIT OVERRIDE
# ==========================================================

@app.route(
    "/submit_override",
    methods=["POST"]
)
def submit_override():

    evaluation_id = request.form.get(
        "evaluation_id"
    )

    new_score = request.form.get(
        "new_score"
    )

    maximum_score = request.form.get(
        "maximum_score"
    )

    reason = request.form.get(
        "reason"
    )


    # ------------------------------------------------------
    # Validate evaluation ID
    # ------------------------------------------------------

    try:

        evaluation_id = int(
            evaluation_id
        )

    except (TypeError, ValueError):

        return (
            "Invalid evaluation ID.",
            400
        )


    # ------------------------------------------------------
    # Validate score
    # ------------------------------------------------------

    try:

        score_number = float(
            new_score
        )

        maximum_number = float(
            maximum_score
        )

    except (TypeError, ValueError):

        return (
            "Invalid score.",
            400
        )


    if score_number < 0:

        return (
            "Score cannot be negative.",
            400
        )


    if score_number > maximum_number:

        return (
            "Score cannot exceed maximum score.",
            400
        )


    if not reason or not reason.strip():

        return (
            "An override reason is required.",
            400
        )


    # ------------------------------------------------------
    # Save override
    # ------------------------------------------------------

    workflow = Workflow()


    saved_record = (
        workflow.repository.override(
            evaluation_id,
            score_number,
            reason.strip()
        )
    )


    return f"""
<!DOCTYPE html>

<html>

<head>

    <title>
        EduMark - Grade Updated
    </title>

</head>

<body>

    <h1>
        Grade Updated
    </h1>


    <p>
        The lecturer has overridden the AI-generated grade.
    </p>


    <h2>

        Final Score:

        {saved_record["final_score"]}

        /

        {saved_record["maximum_score"]}

    </h2>


    <p>

        Student Number:

        {saved_record.get(
            "student_number",
            "Unknown"
        )}

    </p>


    <h3>
        Override Reason
    </h3>


    <p>

        {saved_record["override_reason"]}

    </p>


    <br>


    <a href="/">
        Evaluate another answer
    </a>


    <br><br>


    <a href="/dashboard">
        Lecturer Dashboard
    </a>

</body>

</html>
"""

# ==========================================================
# CLEAR ALL EVALUATIONS
# ==========================================================

@app.route(
    "/clear_evaluations",
    methods=["POST"]
)
def clear_evaluations():

    workflow = Workflow()

    workflow.repository.clear_all()

    return """
<!DOCTYPE html>

<html>

<head>

    <title>
        EduMark - Evaluations Cleared
    </title>

</head>

<body>

    <h1>
        Evaluations Cleared
    </h1>

    <p>
        All previous evaluations have been deleted.
    </p>

    <br>

    <a href="/dashboard">
        Return to Dashboard
    </a>

</body>

</html>
"""

# ==========================================================
# DASHBOARD
# ==========================================================

@app.route("/dashboard")
def dashboard():

    workflow = Workflow()


    evaluations = (
        workflow.repository.get_all()
    )


    evaluations = list(
        reversed(evaluations)
    )


    # ------------------------------------------------------
    # Statistics
    # ------------------------------------------------------

    total_evaluations = len(
        evaluations
    )


    reviewed_count = sum(

        1

        for evaluation in evaluations

        if evaluation.get(
            "reviewed",
            False
        )

    )


    pending_count = (
        total_evaluations
        -
        reviewed_count
    )


    # ------------------------------------------------------
    # Average score
    # ------------------------------------------------------

    percentages = []


    for evaluation in evaluations:

        try:

            percentage = (

                float(
                    evaluation.get(
                        "ai_score"
                    )
                )

                /

                float(
                    evaluation.get(
                        "maximum_score"
                    )
                )

            ) * 100


            percentages.append(
                percentage
            )


        except (
            TypeError,
            ValueError,
            ZeroDivisionError
        ):

            pass


    if percentages:

        average_score = (
            sum(percentages)
            /
            len(percentages)
        )

    else:

        average_score = 0


    # ------------------------------------------------------
    # Search
    # ------------------------------------------------------

    search_student = request.args.get(
        "student",
        ""
    ).strip()


    if search_student:

        evaluations = [

            evaluation

            for evaluation in evaluations

            if evaluation.get(
                "student_number",
                ""
            ) == search_student

        ]


    # ------------------------------------------------------
    # Render dashboard template
    # ------------------------------------------------------

    return render_template(
        "dashboard.html",
        evaluations=evaluations,
        total_evaluations=total_evaluations,
        reviewed_count=reviewed_count,
        pending_count=pending_count,
        average_score=average_score,
        search_student=search_student
    )


# ==========================================================
# VIEW EVALUATION
# ==========================================================

@app.route(
    "/evaluation/<int:evaluation_id>"
)
def view_evaluation(
    evaluation_id
):

    workflow = Workflow()


    evaluations = (
        workflow.repository.get_all()
    )


    evaluation = None


    for item in evaluations:

        if item.get(
            "id"
        ) == evaluation_id:

            evaluation = item

            break


    if evaluation is None:

        return (
            "Evaluation not found.",
            404
        )


    reviewed = evaluation.get(
        "reviewed",
        False
    )


    if not reviewed:

        status = "Awaiting Review"

    elif evaluation.get(
        "override_reason"
    ):

        status = "Overridden"

    else:

        status = "Approved"


    return render_template(
        "evaluation.html",
        evaluation=evaluation,
        reviewed=reviewed,
        status=status
    )


# ==========================================================
# START FLASK
# ==========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )