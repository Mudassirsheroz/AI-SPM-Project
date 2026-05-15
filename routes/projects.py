from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import db, Project
from datetime import datetime

projects = Blueprint('projects', __name__)

def admin_or_pm():
    return current_user.role in ['admin', 'project_manager']

@projects.route('/projects')
@login_required
def all_projects():
    if not admin_or_pm():
        flash('Access Denied!')
        return redirect(url_for('dashboard'))
    all_proj = Project.query.all()
    return render_template('projects.html', projects=all_proj)

@projects.route('/projects/add', methods=['GET', 'POST'])
@login_required
def add_project():
    if not admin_or_pm():
        flash('Access Denied!')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        budget = request.form.get('budget')
        deadline = request.form.get('deadline')
        new_project = Project(
            title=title,
            description=description,
            budget=float(budget),
            deadline=datetime.strptime(deadline, '%Y-%m-%d'),
            status='active'
        )
        db.session.add(new_project)
        db.session.commit()
        flash('Project created successfully!')
        return redirect(url_for('projects.all_projects'))
    return render_template('add_project.html')

@projects.route('/projects/delete/<int:id>')
@login_required
def delete_project(id):
    if current_user.role != 'admin':
        flash('Only Admins can delete projects!')
        return redirect(url_for('projects.all_projects'))
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    flash('Project deleted!')
    return redirect(url_for('projects.all_projects'))