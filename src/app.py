# Copyright © 2026 Devin B. Royal. All Rights Reserved.
"""JAVA1KIND™ Subscription Tracking Platform | J1K-MS-STP-005 | v1.0.0"""
import os, secrets
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date

DATA_DIR = Path(os.environ.get('DATA_DIR', Path.home() / '.java1kind' / 'J1K-MS-STP-005'))
DATA_DIR.mkdir(parents=True, exist_ok=True)
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', f'sqlite:///{DATA_DIR}/app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['BRAND_NAME'] = os.environ.get('BRAND_NAME', 'Subscription Tracker')
db = SQLAlchemy(app); login_manager = LoginManager(app); login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)


from decimal import Decimal, ROUND_HALF_UP

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    color = db.Column(db.String(20), default='#3b82d4')

class Subscription(db.Model):
    __tablename__ = 'subscriptions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(200), nullable=False)
    vendor = db.Column(db.String(200))
    amount = db.Column(db.Numeric(10,2), nullable=False)
    billing_cycle = db.Column(db.String(20), default='monthly')
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    renewal_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscriptions.id'))
    amount = db.Column(db.Numeric(10,2), nullable=False)
    paid_date = db.Column(db.Date, default=date.today)

class Reminder(db.Model):
    __tablename__ = 'reminders'
    id = db.Column(db.Integer, primary_key=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscriptions.id'))
    remind_days_before = db.Column(db.Integer, default=7)
    is_enabled = db.Column(db.Boolean, default=True)


@login_manager.user_loader
def load_user(uid): return db.session.get(User, int(uid))
def first_run(): return User.query.count() == 0

@app.before_request
def check_setup():
    if request.endpoint in ('setup','static'): return
    if first_run(): return redirect(url_for('setup'))

@app.route('/setup', methods=['GET','POST'])
def setup():
    if not first_run(): return redirect(url_for('dashboard'))
    if request.method == 'POST':
        u,e,p = request.form.get('username','').strip(), request.form.get('email','').strip(), request.form.get('password','')
        if not (u and e and p): flash('All fields required.','error'); return render_template('setup.html', brand=app.config['BRAND_NAME'])
        user=User(username=u,email=e,role='admin'); user.set_password(p); db.session.add(user); db.session.commit()
        flash('Admin created.','success'); return redirect(url_for('login'))
    return render_template('setup.html', brand=app.config['BRAND_NAME'])

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user=User.query.filter_by(username=request.form.get('username','').strip()).first()
        if user and user.check_password(request.form.get('password','')): login_user(user); return redirect(url_for('dashboard'))
        flash('Invalid credentials.','error')
    return render_template('login.html', brand=app.config['BRAND_NAME'])

@app.route('/logout')
@login_required
def logout(): logout_user(); return redirect(url_for('login'))


@app.route('/')
@login_required
def dashboard():
    total = Subscription.query.filter_by(user_id=current_user.id).count()
    active = Subscription.query.filter_by(user_id=current_user.id, status='active').count()
    m_raw = db.session.query(db.func.sum(Subscription.amount)).filter_by(user_id=current_user.id, status='active', billing_cycle='monthly').scalar() or 0
    a_raw = db.session.query(db.func.sum(Subscription.amount)).filter_by(user_id=current_user.id, status='active', billing_cycle='annual').scalar() or 0
    stats = dict(total=total, active=active, monthly=float(m_raw), annual=float(a_raw),
                 payments=Payment.query.join(Subscription).filter(Subscription.user_id==current_user.id).count())
    upcoming = (Subscription.query.filter_by(user_id=current_user.id, status='active')
                .filter(Subscription.renewal_date.isnot(None), Subscription.renewal_date >= date.today())
                .order_by(Subscription.renewal_date).limit(5).all())
    return render_template('dashboard.html', brand=app.config['BRAND_NAME'], stats=stats, upcoming=upcoming)

@app.route('/subscriptions', methods=['GET','POST'])
@login_required
def subscriptions():
    if request.method == 'POST':
        n, amt = request.form.get('name','').strip(), request.form.get('amount','0')
        if n and amt:
            from decimal import Decimal
            renewal_str = request.form.get('renewal_date','')
            renewal = datetime.strptime(renewal_str,'%Y-%m-%d').date() if renewal_str else None
            cat_id = request.form.get('category_id') or None
            db.session.add(Subscription(user_id=current_user.id, name=n, amount=Decimal(amt),
                                        billing_cycle=request.form.get('billing_cycle','monthly'),
                                        vendor=request.form.get('vendor',''), renewal_date=renewal,
                                        category_id=int(cat_id) if cat_id else None))
            db.session.commit(); flash('Subscription added.','success')
    return render_template('subscriptions.html', brand=app.config['BRAND_NAME'],
                           subscriptions=Subscription.query.filter_by(user_id=current_user.id).all(),
                           categories=Category.query.all())

@app.route('/categories', methods=['GET','POST'])
@login_required
def categories():
    if request.method == 'POST':
        n = request.form.get('name','').strip()
        if n:
            db.session.add(Category(name=n))
            try: db.session.commit(); flash('Category added.','success')
            except: db.session.rollback(); flash('Already exists.','error')
    return render_template('categories.html', brand=app.config['BRAND_NAME'], categories=Category.query.all())

@app.route('/payments', methods=['GET','POST'])
@login_required
def payments():
    if request.method == 'POST':
        sid, amt = request.form.get('subscription_id'), request.form.get('amount','0')
        if sid and amt:
            from decimal import Decimal, InvalidOperation
            sub = db.session.get(Subscription, int(sid)) if sid.isdigit() else None
            if not sub or sub.user_id != current_user.id:
                flash('Subscription not found.','error')
            else:
                try:
                    db.session.add(Payment(subscription_id=sub.id, amount=Decimal(amt))); db.session.commit(); flash('Payment recorded.','success')
                except InvalidOperation:
                    db.session.rollback(); flash('Invalid amount.','error')
    all_p = Payment.query.join(Subscription).filter(Subscription.user_id==current_user.id).all()
    return render_template('payments.html', brand=app.config['BRAND_NAME'], payments=all_p,
                           subscriptions=Subscription.query.filter_by(user_id=current_user.id, status='active').all())


def create_app(testing=False):
    if testing: app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI='sqlite:///:memory:', WTF_CSRF_ENABLED=False)
    with app.app_context(): db.create_all()
    return app

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5105)), debug=False)
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
