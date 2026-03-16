from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"
db = SQLAlchemy(app)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)
    deadline = db.Column(db.Date)
    priority = db.Column(db.Integer, default=1)
    is_done = db.Column(db.Boolean, default=False)

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    # Sortăm după prioritate (desc) și apoi după deadline
    all_tasks = db.session.execute(
        db.select(Todo).order_by(Todo.is_done.asc(), Todo.priority.desc())
    ).scalars().all()
    return render_template('index.html', tasks=all_tasks)


@app.route("/add", methods=["POST"])
def add_task():
    date_str = request.form.get("deadline")
    new_todo = Todo(
        content=request.form.get("content"),
        priority=int(request.form.get("priority")),
        deadline=datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else None
    )
    db.session.add(new_todo)
    db.session.commit()
    return redirect(url_for('home'))


@app.route("/delete/<int:id>")
def delete_task(id):
    task = db.get_or_404(Todo, id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('home'))

@app.route("/done/<int:id>")
def mark_done(id):
    task = db.get_or_404(Todo, id)
    task.is_done = not task.is_done
    db.session.commit()
    return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)