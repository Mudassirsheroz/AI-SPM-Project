import os
from flask import Flask, redirect, url_for, render_template, flash
from flask_login import LoginManager, login_required, current_user
from models.user import db, User
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# ── Role decorators ──────────────────────────────────────────
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access Denied! Admins only.')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

def manager_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['admin', 'project_manager']:
            flash('Access Denied! Managers only.')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

from routes.auth import auth
from routes.projects import projects
from routes.tasks import tasks
from routes.risk import risk
from routes.team import team
from routes.reports import reports

app.register_blueprint(auth)
app.register_blueprint(projects)
app.register_blueprint(tasks)
app.register_blueprint(risk)
app.register_blueprint(team)
app.register_blueprint(reports)

@app.route('/')
def home():
    return redirect(url_for('auth.login'))

@app.route('/dashboard')
@login_required
def dashboard():
    from models.user import Project, Task
    total_projects = Project.query.count()
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(status='completed').count()
    inprogress_tasks = Task.query.filter_by(status='in_progress').count()
    pending_tasks = Task.query.filter_by(status='pending').count()
    high_risk = Task.query.filter_by(priority='high').count()
    return render_template('dashboard.html',
        total_projects=total_projects,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        inprogress_tasks=inprogress_tasks,
        pending_tasks=pending_tasks,
        high_risk=high_risk
    )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Database tables created!")
    app.run(debug=True)