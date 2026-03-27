from pathlib import Path

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

from Helper import analyze_note_image


app = Flask(__name__)
OUTPUT_DIR = Path("static/Output")
REAL_THRESHOLD = 0.65
SUPPORTED_NOTES = {"10", "20", "50", "100", "200", "500"}


def clear_output_dir():
    for file_path in OUTPUT_DIR.iterdir():
        if file_path.is_file():
            file_path.unlink()


@app.route("/")
def main():
    return render_template("index.html")


@app.route("/index/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")

    images = [img for img in request.files.getlist("image") if img and img.filename]
    option = request.form.get("optradio")

    if not images:
        return render_template("index.html", error="Please upload at least one note image.")

    if not option:
        return render_template("index.html", error="Please select the note value.")

    if option not in SUPPORTED_NOTES:
        return render_template("index.html", error="Please select a supported note value.")

    clear_output_dir()

    results = []
    genuine_count = 0
    fake_count = 0

    for index, img in enumerate(images, start=1):
        filename = secure_filename(img.filename) or f"note_{index}.jpg"
        saved_image = OUTPUT_DIR / filename
        img.save(saved_image)

        score = analyze_note_image(str(saved_image), option)
        is_genuine = score >= REAL_THRESHOLD

        if is_genuine:
            genuine_count += 1
        else:
            fake_count += 1

        results.append(
            {
                "filename": filename,
                "image_path": saved_image.as_posix(),
                "status": "The note is Genuine" if is_genuine else "The note is Fake",
                "score": round(score * 100, 2),
            }
        )

    note_value = int(option)
    summary = {
        "uploaded_count": len(results),
        "genuine_count": genuine_count,
        "fake_count": fake_count,
        "note_value": note_value,
        "genuine_total": genuine_count * note_value,
    }

    return render_template("prediction.html", results=results, summary=summary)


@app.route("/about/")
def about():
    return render_template("about.html")


@app.route("/timeline/")
def timeline():
    return render_template("timeline.html")


if __name__ == "__main__":
    app.run(debug=True)
