from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from datetime import datetime
from itertools import groupby
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret-key-1234' # Required for the Pop-up to work!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///church.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ================= DATABASE MODELS =================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

class VisitRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    visit_date = db.Column(db.String(50))
    kids_info = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(50))
    time = db.Column(db.String(50))
    title = db.Column(db.String(100))
    description = db.Column(db.Text)
    icon = db.Column(db.String(10))

# ================= HELPER FUNCTIONS =================
def get_sorted_events():
    events = Event.query.all()
    day_order = {
        'Sunday': 0, 'Monday': 1, 'Tuesday': 2, 'Wednesday': 3,
        'Thursday': 4, 'Friday': 5, 'Saturday': 6
    }
    def sort_key(event):
        day_rank = day_order.get(event.day, 7)
        try:
            time_obj = datetime.strptime(event.time, "%I:%M %p")
        except:
            time_obj = datetime.min
        return (day_rank, time_obj)
    return sorted(events, key=sort_key)

# ================= INITIAL SETUP =================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        db.session.add(User(username='admin', password='password123'))
        if not Event.query.first():
            db.session.add(Event(day="Sunday", time="10:30 AM", title="Worship Service", description="Live worship.", icon="☀️"))
        db.session.commit()

# ================= PUBLIC ROUTES =================
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/new-here')
def new_here():
    return render_template('new-here.html')

@app.route('/events')
def events():
    sorted_events = get_sorted_events()
    grouped_data = []
    for day, items in groupby(sorted_events, key=lambda x: x.day):
        grouped_data.append((day, list(items)))
    return render_template('events.html', grouped_events=grouped_data)

@app.route('/plan-visit', methods=['GET', 'POST'])
def plan_visit():
    if request.method == 'POST':
        db.session.add(VisitRequest(
            name=request.form.get('name'),
            email=request.form.get('email'),
            visit_date=request.form.get('date'),
            kids_info=request.form.get('kids')
        ))
        db.session.commit()
        
        # --- NEW: SEND SUCCESS MESSAGE ---
        flash("Thank you! Your visit has been scheduled.", "success")
        
        # Stay on this page so they see the popup
        return redirect(url_for('plan_visit'))
    
    return render_template('visit.html')

@app.route('/watch')
def watch():
    return render_template('watch.html')

@app.route('/next-step')
def next_step():
    return render_template('next-step.html')

@app.route('/get-connected')
def get_connected():
    return render_template('connect.html')

@app.route('/give')
def give():
    return render_template('give.html')

# ================= ADMIN PORTAL ROUTES =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and user.password == request.form.get('password'):
            login_user(user)
            return redirect(url_for('dashboard'))
    return render_template('admin/login.html')

@app.route('/admin')
@login_required
def dashboard():
    visits = VisitRequest.query.order_by(VisitRequest.timestamp.desc()).all()
    sorted_events = get_sorted_events()
    return render_template('admin/dashboard.html', visits=visits, events=sorted_events)

@app.route('/admin/add-event', methods=['GET', 'POST'])
@login_required
def add_event():
    if request.method == 'POST':
        db.session.add(Event(
            day=request.form.get('day'),
            time=request.form.get('time'),
            title=request.form.get('title'),
            description=request.form.get('description'),
            icon=request.form.get('icon')
        ))
        db.session.commit()
        return redirect(url_for('dashboard'))
    return render_template('admin/add_event.html')

@app.route('/admin/delete-event/<int:id>')
@login_required
def delete_event(id):
    db.session.delete(Event.query.get(id))
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/admin/edit-event/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_event(id):
    event = Event.query.get(id)
    if request.method == 'POST':
        event.day = request.form.get('day')
        event.time = request.form.get('time')
        event.title = request.form.get('title')
        event.description = request.form.get('description')
        db.session.commit()
        return redirect(url_for('dashboard'))
    return render_template('admin/edit_event.html', event=event)

@app.route('/admin/delete-visit/<int:id>')
@login_required
def delete_visit(id):
    db.session.delete(VisitRequest.query.get(id))
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)