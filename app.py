from flask import Flask, render_template, request,  redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String
import datetime

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobs.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy()
db.init_app(app)

class Job(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str] = mapped_column(String(100),nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    dispatchDate: Mapped[datetime.date]
    status: Mapped[str] = mapped_column(String(30), nullable=False)


@app.route("/")
def index():
    jobs = db.session.execute(db.select(Job)).scalars()
    return render_template('index.html', jobs=jobs)

@app.route("/add", methods=["POST"])
def add_job():
    if request.method == "POST":
        newDate = request.form["dispatchDate"]
        newestDate = datetime.datetime.strptime(newDate, "%Y-%m-%d").date()
        job = Job(company=request.form["company"],
                  role=request.form["role"],
                  dispatchDate=newestDate,
                  status=request.form["status"])
        db.session.add(job)
        db.session.commit()
    return redirect(url_for('index'))

@app.route("/delete/<int:id>", methods=["POST"])
def delete_job(id):
    job = db.get_or_404(Job, id)
    if request.method == "POST":
        db.session.delete(job)
        db.session.commit()
    return redirect(url_for('index'))

@app.route("/edit/<id>", methods=["GET", "POST"])
def editEntryPage(id):
    job = db.get_or_404(Job, id)
    if request.method == "POST":
        job.company = request.form["company"]
        job.role = request.form["role"]
        job.dispatchDate = datetime.datetime.strptime(request.form["dispatchDate"], "%Y-%m-%d").date()
        job.status = request.form["status"]
        db.session.commit()
        return redirect(url_for("index"))
    return render_template("editEntryPage.html", job=job)


with app.app_context():
    db.create_all()