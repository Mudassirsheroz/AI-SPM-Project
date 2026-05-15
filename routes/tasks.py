from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import db, Task, Project, User
from datetime import datetime

tasks = Blueprint('tasks', __name__)

@tasks.route('/tasks')
@login_required
def all_tasks():
    # Developer sirf apne tasks dekhe
    if current_user.role == 'developer':
        all_t = Task.query.filter_by(assigned_to=current_user.id).all()
    else:
        all_t = Task.query.all()
    all_p = Project.query.all()
    all_u = User.query.all()
    return render_template('tasks.html', tasks=all_t, projects=all_p, users=all_u)

@tasks.route('/tasks/add', methods=['GET', 'POST'])
@login_required
def add_task():
    # Sirf Admin aur PM task add kar sakte hain
    if current_user.role == 'developer':
        flash('Access Denied! Only Managers can add tasks.')
        return redirect(url_for('tasks.all_tasks'))
    projects = Project.query.all()
    users = User.query.all()
    if request.method == 'POST':
        title = request.form.get('title')
        project_id = request.form.get('project_id')
        assigned_to = request.form.get('assigned_to')
        priority = request.form.get('priority')
        due_date = request.form.get('due_date')
        new_task = Task(
            title=title,
            project_id=int(project_id),
            assigned_to=int(assigned_to),
            priority=priority,
            status='pending',
            due_date=datetime.strptime(due_date, '%Y-%m-%d')
        )
        db.session.add(new_task)
        db.session.commit()
        flash('Task created successfully!')
        return redirect(url_for('tasks.all_tasks'))
    return render_template('add_task.html', projects=projects, users=users)

@tasks.route('/tasks/update/<int:id>/<status>')
@login_required
def update_task(id, status):
    task = Task.query.get_or_404(id)
    # Developer sirf apna task update kar sakta hai
    if current_user.role == 'developer' and task.assigned_to != current_user.id:
        flash('Access Denied! You can only update your own tasks.')
        return redirect(url_for('tasks.all_tasks'))
    task.status = status
    db.session.commit()
    flash('Task updated!')
    return redirect(url_for('tasks.all_tasks'))

@tasks.route('/tasks/delete/<int:id>')
@login_required
def delete_task(id):
    # Sirf Admin delete kar sakta hai
    if current_user.role != 'admin':
        flash('Access Denied! Only Admins can delete tasks.')
        return redirect(url_for('tasks.all_tasks'))
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted!')
    return redirect(url_for('tasks.all_tasks'))