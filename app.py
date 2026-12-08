import os

from flask import Flask, redirect, render_template, session, url_for

from database import init_db
from routes.auth import auth_bp
from routes.categories import categories_bp
from routes.create_task import create_task_bp
from routes.delete_task import delete_task_bp
from routes.list_tasks import list_tasks_bp
from routes.profile import profile_bp
from routes.summary import summary_bp
from routes.update_task import update_task_bp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-planify")

init_db()
app.register_blueprint(auth_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(create_task_bp)
app.register_blueprint(list_tasks_bp)
app.register_blueprint(update_task_bp)
app.register_blueprint(delete_task_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(summary_bp)


@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template("index.html", username=session.get("username"))


if __name__ == "__main__":
    app.run(debug=True)
