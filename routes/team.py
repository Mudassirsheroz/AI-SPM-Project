from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from models.user import db, User

team = Blueprint('team', __name__)

@team.route('/team')
@login_required
def all_team():
    if current_user.role != 'admin':
        flash('Access Denied! Only Admins can view team.')
        return redirect(url_for('dashboard'))
    members = User.query.all()
    return render_template('team.html', members=members)

@team.route('/team/delete/<int:id>')
@login_required
def delete_user(id):
    if current_user.role != 'admin':
        flash('Access Denied!')
        return redirect(url_for('dashboard'))
    # Apna aap ko delete nahi kar sakta
    if id == current_user.id:
        flash('You cannot delete your own account!')
        return redirect(url_for('team.all_team'))
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash(f'{user.name} deleted successfully!')
    return redirect(url_for('team.all_team'))