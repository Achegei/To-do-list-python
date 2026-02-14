# imports
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_scss import Scss
from datetime import datetime, timezone

# my app
app = Flask(__name__)
Scss(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"MyTask('{self.content}', '{self.created_at}')"

    with app.app_context():
        db.create_all()


@app.route("/", methods=['GET', 'POST'])
def index():

    if request.method == 'POST':
        task_content = request.form.get('content')

        if not task_content or task_content.strip() == "":
            return redirect('/')

        new_task = MyTask(content=task_content.strip())

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/')
        except Exception as e:
            return f"An error occurred while adding the task: {e}"

    # This runs only for GET
    tasks = MyTask.query.order_by(MyTask.created_at).all()
    return render_template('index.html', tasks=tasks)

# delete task


@app.route("/delete/<int:id>")
def delete_task(id):
    task = MyTask.query.get_or_404(id)

    try:
        db.session.delete(task)
        db.session.commit()
        return redirect('/')
    except Exception as e:
        return f"An error occurred while deleting the task: {e}"


@app.route("/update/<int:id>", methods=['GET', 'POST'])
def update_task(id):
    task = MyTask.query.get_or_404(id)

    if request.method == 'POST':
        task.content = request.form.get('content')
        try:
            db.session.commit()
            return redirect('/')
        except Exception as e:
            return f"An error occurred while updating the task: {e}"

    return render_template('update.html', task=task)


if __name__ == "__main__":
    app.run(debug=True)
