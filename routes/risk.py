from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from ml_model.risk_model import predict_risk, train_model
from models.user import db, Risk, Project

risk = Blueprint('risk', __name__)

@risk.route('/risk', methods=['GET', 'POST'])
@login_required
def risk_prediction():
    if current_user.role == 'developer':
        flash('Access Denied! Only Managers can access Risk AI.')
        return redirect(url_for('dashboard'))

    result = None
    confidence = None
    projects = Project.query.all()
    history = Risk.query.order_by(Risk.created_at.desc()).limit(5).all()

    if request.method == 'POST':
        pending_tasks = int(request.form.get('pending_tasks'))
        days_remaining = int(request.form.get('days_remaining'))
        team_size = int(request.form.get('team_size'))
        completion = int(request.form.get('completion'))
        budget_used = int(request.form.get('budget_used', 50))
        overdue_tasks = int(request.form.get('overdue_tasks', 0))
        project_id = request.form.get('project_id')

        result, confidence = predict_risk(
            pending_tasks, days_remaining, team_size,
            completion, budget_used, overdue_tasks
        )

        # Save to history
        new_risk = Risk(
            project_id=int(project_id) if project_id else None,
            risk_level=result,
            prediction=f"{result} ({confidence}%)"
        )
        db.session.add(new_risk)
        db.session.commit()

        history = Risk.query.order_by(Risk.created_at.desc()).limit(5).all()

    return render_template('risk.html',
        result=result,
        confidence=confidence,
        projects=projects,
        history=history
    )

@risk.route('/train')
@login_required
def train():
    if current_user.role != 'admin':
        flash('Access Denied!')
        return redirect(url_for('dashboard'))
    train_model()
    flash('✅ Model Trained Successfully!')
    return redirect(url_for('risk.risk_prediction'))