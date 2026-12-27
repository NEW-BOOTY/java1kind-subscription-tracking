# Copyright © Devin B. Royal. All Rights Reserved.
"""Tests for Subscription Tracking Platform (J1K-MS-STP-005)"""
import sys, os, pytest
from decimal import Decimal
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

@pytest.fixture
def app():
    import sys as _sys
    _sys.modules.pop('app', None)
    os.environ['DATABASE_URL'] = 'sqlite://'
    from app import create_app, db
    application = create_app(testing=True)
    with application.app_context(): db.create_all(); yield application; db.drop_all()

@pytest.fixture
def client(app): return app.test_client()

@pytest.fixture
def auth_client(app, client):
    from app import db, User
    with app.app_context(): u=User(username='admin',email='admin@test.com'); u.set_password('pass123'); db.session.add(u); db.session.commit()
    client.post('/login', data={'username':'admin','password':'pass123'}); return client

def test_app_creates(app): assert app is not None
def test_db_init(app):
    from app import User
    with app.app_context(): assert User.query.count() == 0
def test_login_200(client, app):
    from app import db, User
    with app.app_context(): u=User(username='a',email='a@a.com'); u.set_password('p'); db.session.add(u); db.session.commit()
    assert client.get('/login').status_code == 200
def test_setup_200(client): assert client.get('/setup').status_code == 200
def test_first_run_redirect(client):
    r=client.get('/', follow_redirects=False); assert r.status_code in (301,302) and b'setup' in r.headers.get('Location','').encode()
def test_create_admin(client, app):
    client.post('/setup', data={'username':'admin','email':'a@a.com','password':'p'}, follow_redirects=True)
    from app import User
    with app.app_context(): assert User.query.count() == 1
def test_authenticate(client, app):
    from app import db, User
    with app.app_context(): u=User(username='admin',email='admin@test.com'); u.set_password('pass'); db.session.add(u); db.session.commit()
    assert client.post('/login', data={'username':'admin','password':'pass'}, follow_redirects=True).status_code == 200
def test_dashboard_requires_auth(client): assert client.get('/', follow_redirects=False).status_code in (301,302)
def test_add_subscription(auth_client, app):
    auth_client.post('/subscriptions', data={'name':'Netflix','amount':'15.99','billing_cycle':'monthly','vendor':'Netflix'}, follow_redirects=True)
    from app import Subscription
    with app.app_context(): assert Subscription.query.filter_by(name='Netflix').count() == 1
def test_decimal_precision(app):
    from app import db, User, Subscription
    with app.app_context():
        u=User(username='u',email='u@u.com'); u.set_password('p'); db.session.add(u); db.session.commit()
        sub=Subscription(user_id=u.id,name='Adobe',amount=Decimal('54.99')); db.session.add(sub); db.session.commit()
        assert sub.amount == Decimal('54.99')
def test_add_category(auth_client, app):
    auth_client.post('/categories', data={'name':'SaaS Tools'}, follow_redirects=True)
    from app import Category
    with app.app_context(): assert Category.query.filter_by(name='SaaS Tools').count() == 1
def test_record_payment(auth_client, app):
    from app import db, User, Subscription, Payment
    with app.app_context():
        u=User.query.first(); sub=Subscription(user_id=u.id,name='Slack',amount=Decimal('10.00')); db.session.add(sub); db.session.commit(); sid=sub.id
    auth_client.post('/payments', data={'subscription_id':str(sid),'amount':'10.00'}, follow_redirects=True)
    with app.app_context(): assert Payment.query.filter_by(subscription_id=sid).count() == 1
def test_sub_default_active(app):
    from app import db, User, Subscription
    with app.app_context():
        u=User(username='u2',email='u2@u.com'); u.set_password('p'); db.session.add(u); db.session.commit()
        sub=Subscription(user_id=u.id,name='T',amount=Decimal('9.99')); db.session.add(sub); db.session.commit()
        assert sub.status == 'active'
def test_data_persists(app):
    from app import db, Category
    with app.app_context(): c=Category(name='PC'); db.session.add(c); db.session.commit(); cid=c.id
    with app.app_context(): assert db.session.get(Category, cid).name == 'PC'
# Copyright © Devin B. Royal. All Rights Reserved.
