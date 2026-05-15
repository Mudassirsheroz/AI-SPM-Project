from flask import Blueprint, render_template, make_response, flash, redirect, url_for
from flask_login import login_required, current_user
from models.user import db, Project, Task, User, Risk
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io

reports = Blueprint('reports', __name__)

@reports.route('/reports')
@login_required
def all_reports():
    # Sirf Admin aur PM reports dekh sakte hain
    if current_user.role == 'developer':
        flash('Access Denied! Only Managers can view reports.')
        return redirect(url_for('dashboard'))

    total_projects = Project.query.count()
    total_tasks = Task.query.count()
    total_users = User.query.count()
    completed_tasks = Task.query.filter_by(status='completed').count()
    pending_tasks = Task.query.filter_by(status='pending').count()
    inprogress_tasks = Task.query.filter_by(status='in_progress').count()
    active_projects = Project.query.filter_by(status='active').count()
    all_projects = Project.query.all()
    all_tasks = Task.query.all()

    return render_template('reports.html',
        total_projects=total_projects,
        total_tasks=total_tasks,
        total_users=total_users,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        inprogress_tasks=inprogress_tasks,
        active_projects=active_projects,
        all_projects=all_projects,
        all_tasks=all_tasks
    )

@reports.route('/reports/export')
@login_required
def export_pdf():
    if current_user.role == 'developer':
        flash('Access Denied!')
        return redirect(url_for('dashboard'))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    title = Paragraph("AI-Powered SPM System — Project Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    summary = Paragraph("Project Summary", styles['Heading2'])
    elements.append(summary)
    elements.append(Spacer(1, 10))

    total_projects = Project.query.count()
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(status='completed').count()
    pending_tasks = Task.query.filter_by(status='pending').count()

    summary_data = [
        ['Metric', 'Value'],
        ['Total Projects', str(total_projects)],
        ['Total Tasks', str(total_tasks)],
        ['Completed Tasks', str(completed_tasks)],
        ['Pending Tasks', str(pending_tasks)],
    ]

    summary_table = Table(summary_data, colWidths=[300, 200])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00d4ff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f5f5f5')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 30))

    proj_title = Paragraph("All Projects", styles['Heading2'])
    elements.append(proj_title)
    elements.append(Spacer(1, 10))

    all_projects = Project.query.all()
    proj_data = [['#', 'Project Title', 'Budget ($)', 'Deadline', 'Status']]
    for i, p in enumerate(all_projects, 1):
        proj_data.append([
            str(i), p.title, str(p.budget),
            p.deadline.strftime('%d %b %Y'), p.status
        ])

    proj_table = Table(proj_data, colWidths=[30, 200, 100, 100, 80])
    proj_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066ff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    elements.append(proj_table)
    elements.append(Spacer(1, 30))

    task_title = Paragraph("All Tasks", styles['Heading2'])
    elements.append(task_title)
    elements.append(Spacer(1, 10))

    all_tasks = Task.query.all()
    task_data = [['#', 'Task Title', 'Priority', 'Status', 'Due Date']]
    for i, t in enumerate(all_tasks, 1):
        task_data.append([
            str(i), t.title, t.priority, t.status,
            t.due_date.strftime('%d %b %Y') if t.due_date else 'N/A'
        ])

    task_table = Table(task_data, colWidths=[30, 200, 80, 100, 100])
    task_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066ff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    elements.append(task_table)

    doc.build(elements)
    buffer.seek(0)

    response = make_response(buffer.read())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=SPM_Report.pdf'
    return response