from flask import Flask, render_template, request,  redirect, url_for
from flask_migrate import Migrate, upgrade
from extension import db
import enum
import datetime
from models import Job, Company

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobs.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

migrate = Migrate(app, db)
db.init_app(app)

class status(enum.Enum):
    APPLIED = "applied",
    ACCEPTED = "accepted",
    DENIED = "denied",
    APPOINTMENT = "appointment"



@app.route("/")
def index():
    jobs = db.session.execute(db.select(Job)).scalars()
    return render_template('index.html', jobs=jobs)

@app.route("/add", methods=["POST"])
def add_job():
    newDate = request.form["dispatchDate"]
    newestDate = datetime.datetime.strptime(newDate, "%Y-%m-%d").date()
    company_name = request.form["company"]
    location = request.form["location"]

    company_obj = Company.get_or_create(company_name, location)
    
    job = Job(
                company=company_obj,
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

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def editEntryPage(id):
    job = db.get_or_404(Job, id)
    if request.method == "POST":
        job.company = request.form["company"]
        job.role = request.form["role"]
        if (job.dispatchDate):
            job.dispatchDate = datetime.datetime.strptime(request.form["dispatchDate"], "%Y-%m-%d").date()
        job.status = request.form["status"]
        db.session.commit()
        return redirect(url_for("index"))
    return render_template("editEntryPage.html", job=job)


with app.app_context():
    upgrade()