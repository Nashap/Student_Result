from flask import Flask, render_template, request, send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import io

app = Flask(__name__)

# ---------------- Grade Calculation ----------------

def calculate_grade(mark, maxm):
    pct = (mark / maxm) * 100
    if pct >= 90: return "A+"
    if pct >= 80: return "A"
    if pct >= 70: return "B+"
    if pct >= 60: return "B"
    if pct >= 50: return "C"
    if pct >= 40: return "D"
    return "F"


def grade_point(grade):
    return {
        "A+": 10, "A": 9, "B+": 8, "B": 7,
        "C": 6, "D": 5, "F": 0
    }.get(grade, 0)


# ---------------- Routes ----------------

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        maxm = int(request.form["maxm"])

        subjects = []
        total = 0
        grade_points = []

        for i in range(1, 6):
            sub = request.form.get(f"sub{i}")
            mark = int(request.form.get(f"mark{i}"))
            gr = calculate_grade(mark, maxm)
            gp = grade_point(gr)

            subjects.append([sub, mark, gr, gp])
            total += mark
            grade_points.append(gp)

        percentage = round((total / (5 * maxm)) * 100, 2)
        cgpa = round(sum(grade_points) / 5, 2)

        return render_template(
            "result.html",
            name=name,
            subjects=subjects,
            total=total,
            percentage=percentage,
            cgpa=cgpa,
            maxm=maxm
        )

    return render_template("index.html")


@app.route("/download_pdf", methods=["POST"])
def download_pdf():
    name = request.form["name"]
    maxm = int(request.form["maxm"])
    subjects = eval(request.form["subjects"])
    total = int(request.form["total"])
    percentage = float(request.form["percentage"])
    cgpa = float(request.form["cgpa"])

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()

    story = [
        Paragraph(f"Result Card - {name}", styles["Title"]),
        Spacer(1, 12)
    ]

    # Table
    table_data = [["Subject", "Marks", "Grade", "GP"]] + subjects
    table = Table(table_data, style=[
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkgray),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ])
    story.append(table)
    story.append(Spacer(1, 12))

    story.append(Paragraph(f"Total: {total}", styles["Normal"]))
    story.append(Paragraph(f"Percentage: {percentage} %", styles["Normal"]))
    story.append(Paragraph(f"CGPA: {cgpa}", styles["Normal"]))

    doc.build(story)
    buf.seek(0)

    return send_file(buf, as_attachment=True, download_name="result.pdf")


if __name__ == "__main__":
    app.run(debug=True)
