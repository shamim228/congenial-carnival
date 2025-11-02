from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET', 'devsecret')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///requests.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Basic admin credentials (change before production)
app.config['ADMIN_USERNAME'] = os.environ.get('ADMIN_USERNAME', 'admin')
app.config['ADMIN_PASSWORD'] = os.environ.get('ADMIN_PASSWORD', 'adminpass')

db = SQLAlchemy(app)

# Import models here to avoid circular imports when running script
class Request(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    requester_name = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(40), nullable=False, default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'requester_name': self.requester_name,
            'department': self.department,
            'category': self.category,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

# Flask 3.x compatible version of before_first_request
@app.before_request
def create_tables_once():
    if not hasattr(app, '_tables_created'):
        db.create_all()
        app._tables_created = True


# Simple departments data (could be replaced with external URL)
DEFAULT_DEPARTMENTS = [
    "Human Resources",
    "Finance",
    "Operations",
    "IT",
    "Sales",
    "Administration"
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['GET','POST'])
def submit_request():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        department = request.form.get('department', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        if not (name and department and category and description):
            flash('All fields are required.', 'danger')
            return redirect(url_for('submit_request'))
        new_req = Request(
            requester_name=name,
            department=department,
            category=category,
            description=description,
            status='Pending'
        )
        db.session.add(new_req)
        db.session.commit()
        # Send notification (mock or real if configured)
        send_email_notification(new_req)
        flash('Request submitted successfully.', 'success')
        return redirect(url_for('index'))
    return render_template('submit_request.html')

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == app.config['ADMIN_USERNAME'] and password == app.config['ADMIN_PASSWORD']:
            session['admin_logged_in'] = True
            flash('Logged in as admin.', 'success')
            return redirect(url_for('admin_view'))
        flash('Invalid credentials.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Logged out.', 'info')
    return redirect(url_for('index'))

def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Admin login required.', 'warning')
            return redirect(url_for('admin_login'))
        return fn(*args, **kwargs)
    return wrapper

@app.route('/admin')
@admin_required
def admin_view():
    # optional filtering
    status_filter = request.args.get('status')
    if status_filter:
        requests_q = Request.query.filter_by(status=status_filter).order_by(Request.created_at.desc()).all()
    else:
        requests_q = Request.query.order_by(Request.created_at.desc()).all()
    return render_template('admin_view.html', requests=requests_q)

@app.route('/admin/update/<int:req_id>', methods=['POST'])
@admin_required
def admin_update(req_id):
    req = Request.query.get_or_404(req_id)
    new_status = request.form.get('status')
    req.status = new_status
    db.session.commit()
    # automation: perform action when resolved
    if new_status.lower() == 'resolved':
        # you could add additional automation here (notifications, logging etc.)
        app.logger.info(f"Request {req.id} marked resolved.")
    flash('Request updated.', 'success')
    return redirect(url_for('admin_view'))

@app.route('/api/departments')
def api_departments():
    # This endpoint returns JSON for department data (demonstrates API)
    return jsonify({"departments": DEFAULT_DEPARTMENTS})

@app.route('/api/requests')
def api_requests():
    all_reqs = Request.query.order_by(Request.created_at.desc()).all()
    return jsonify([r.to_dict() for r in all_reqs])

def send_email_notification(request_obj):
    """Mock email notification function.
    If you want to integrate a real email provider, replace this function's body
    with API calls to SendGrid/Mailgun using credentials from environment variables.
    """
    try:
        # Example: try to use SendGrid if available (not required)
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail
        SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
        if SENDGRID_API_KEY:
            message = Mail(
                from_email='no-reply@example.com',
                to_emails='it-support@example.com',
                subject=f'New IT Request from {request_obj.requester_name}',
                plain_text_content=f"Request: {request_obj.category}\nDescription: {request_obj.description}"
            )
            sg = SendGridAPIClient(SENDGRID_API_KEY)
            response = sg.send(message)
            app.logger.info('SendGrid response: %s', response.status_code)
            return
    except Exception as e:
        app.logger.debug('SendGrid not configured or failed: %s', e)
    # Fallback: print to console (suitable for demo)
    print('--- New IT Request Notification ---')
    print(f'From: {request_obj.requester_name}')
    print(f'Department: {request_obj.department}')
    print(f'Category: {request_obj.category}')
    print('Description:')
    print(request_obj.description)
    print('------------------------------------')

if __name__ == '__main__':
    app.run(debug=True)
