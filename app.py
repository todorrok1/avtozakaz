import os
import re
import sqlite3
from datetime import datetime, timedelta

from flask import (Flask, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'avtozakaz.db')

app = Flask(__name__)
app.secret_key = 'avtozakaz-2026-session-key'

CLASSES = ['эконом', 'комфорт', 'бизнес']
BODIES = ['седан', 'хэтчбек', 'кроссовер', 'минивэн']
PICKUPS = ['Самовывоз из пункта выдачи', 'Доставка по адресу']
PAYMENTS = ['Банковская карта', 'СБП', 'Наличные при получении', 'Безналичный расчёт']
STATUSES = ['Новая', 'Подтверждена', 'Выполнена', 'Отклонена']

CARS = [
    ('Kia Rio X', 'эконом', 'хэтчбек', 2600, 'kia-riox.jpg', '1.6 л · автомат · 5 мест',
     'Бойкий городской хэтчбек с приподнятым клиренсом и багажником на 390 л.'),
    ('Toyota Corolla', 'комфорт', 'седан', 3900, 'toyota-corolla.jpg', '1.6 л · вариатор · 5 мест',
     'Классический седан для города и трассы: экономичный и вместительный.'),
    ('Mercedes-Benz E-Class', 'бизнес', 'седан', 11000, 'mercedes-e.jpg', '2.0 л · автомат · 5 мест',
     'Представительский седан для деловых встреч и торжественных поездок.'),
    ('LADA Azimut', 'комфорт', 'кроссовер', 4200, 'lada-azimut.jpg', '1.8 л · вариатор · 5 мест',
     'Новый российский кроссовер с богатой комплектацией и высоким клиренсом.'),
    ('Geely Coolray X50', 'комфорт', 'кроссовер', 4000, 'geely-x50.jpg', '1.5 л · робот · 5 мест',
     'Динамичный кроссовер с панорамной крышей и камерой кругового обзора.'),
    ('Mazda CX-5', 'комфорт', 'кроссовер', 5200, 'mazda-cx5.jpg', '2.0 л · автомат · 5 мест',
     'Надёжный семейный кроссовер с отличной управляемостью и отделкой салона.'),
    ('Hyundai Bayon', 'эконом', 'кроссовер', 2900, 'hyundai-bayon.jpg', '1.4 л · автомат · 5 мест',
     'Компактный кроссовер для города: небольшой расход и лёгкая парковка.'),
    ('Volkswagen T-Cross', 'эконом', 'кроссовер', 3100, 'vw-tcross.jpg', '1.0 л · автомат · 5 мест',
     'Практичный кроссовер с современной мультимедиа и вместительным багажником.'),
    ('Geely Monjaro', 'бизнес', 'кроссовер', 8500, 'geely-monjaro.jpg', '2.0 л · автомат · 5 мест',
     'Флагманский кроссовер: полный привод, кожаный салон, панорамная крыша.'),
    ('Mercedes-Benz GLE Coupe', 'бизнес', 'кроссовер', 13000, 'mercedes-gle-coupe.jpg', '3.0 л · автомат · 5 мест',
     'Купе-кроссовер представительского класса с полным приводом 4MATIC.'),
    ('Mercedes-AMG GLE 53', 'бизнес', 'кроссовер', 15000, 'mercedes-gle-amg.jpg', '3.0 л · автомат · 5 мест',
     'Спортивная версия GLE: 435 л. с., пневмоподвеска и спортивный салон.'),
    ('GAC M8', 'комфорт', 'минивэн', 7000, 'gac-m8.jpg', '2.0 л · автомат · 7 мест',
     'Комфортный минивэн для больших компаний и поездок с водителем.'),
    ('Hongqi HQ9', 'бизнес', 'минивэн', 14000, 'hongqi-hq9.jpg', '2.0 л · автомат · 7 мест',
     'Премиальный минивэн с VIP-салоном второго ряда и электрическими дверями.'),
    ('Deepal S7', 'комфорт', 'кроссовер', 5500, 'deepal-s7.jpg', 'электро · автомат · 5 мест',
     'Электрокроссовер с запасом хода 500 км и панорамной крышей.'),
]

LOGIN_RE = re.compile(r'^[A-Za-z0-9]{6,}$')
FIO_RE = re.compile(r'^[А-Яа-яЁё\s]+$')
PHONE_RE = re.compile(r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$')


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            fio TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            car_class TEXT NOT NULL,
            body_type TEXT NOT NULL,
            price INTEGER NOT NULL,
            image TEXT NOT NULL,
            specs TEXT NOT NULL,
            description TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            car_id INTEGER NOT NULL REFERENCES cars(id),
            start_at TEXT NOT NULL,
            pickup TEXT NOT NULL,
            address TEXT,
            payment TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Новая',
            created_at TEXT NOT NULL
        );
    ''')
    cur = db.execute('SELECT COUNT(*) FROM cars')
    if cur.fetchone()[0] == 0:
        db.executemany('INSERT INTO cars (name, car_class, body_type, price, image, specs, description) '
                       'VALUES (?, ?, ?, ?, ?, ?, ?)', CARS)
    cur = db.execute('SELECT COUNT(*) FROM users WHERE is_admin = 1')
    if cur.fetchone()[0] == 0:
        db.execute('INSERT INTO users (login, password_hash, fio, phone, email, is_admin, created_at) '
                   'VALUES (?, ?, ?, ?, ?, 1, ?)',
                   ('Admin26', generate_password_hash('Demo20'), 'Администратор портала',
                    '8(900)000-00-00', 'admin@avtozakaz.ru', now()))

    cur = db.execute('SELECT COUNT(*) FROM users WHERE is_admin = 0')
    if cur.fetchone()[0] == 0:
        db.execute('INSERT INTO users (login, password_hash, fio, phone, email, is_admin, created_at) '
                   'VALUES (?, ?, ?, ?, ?, 0, ?)',
                   ('client26', generate_password_hash('Client2026'), 'Смирнова Ольга Петровна',
                    '8(921)456-78-90', 'olga@mail.ru', now()))
        client_id = db.execute('SELECT id FROM users WHERE login = ?', ('client26',)).fetchone()[0]
        day = timedelta(days=3)
        first = (datetime.now() + day).strftime('%Y-%m-%dT%H:%M')
        second = (datetime.now() + day * 4).strftime('%Y-%m-%dT%H:%M')
        db.execute('INSERT INTO applications (user_id, car_id, start_at, pickup, address, payment, status, created_at) '
                   'VALUES (?, (SELECT id FROM cars WHERE name = ?), ?, ?, ?, ?, ?, ?)',
                   (client_id, 'Mazda CX-5', first, 'Доставка по адресу',
                    'Москва, ул. Тверская, 8', 'СБП', 'Подтверждена', now()))
        db.execute('INSERT INTO applications (user_id, car_id, start_at, pickup, address, payment, status, created_at) '
                   'VALUES (?, (SELECT id FROM cars WHERE name = ?), ?, ?, ?, ?, ?, ?)',
                   (client_id, 'Kia Rio X', second, 'Самовывоз из пункта выдачи',
                    None, 'Банковская карта', 'Новая', now()))
    db.commit()
    db.close()


def now():
    return datetime.now().strftime('%d.%m.%Y %H:%M')


def current_user():
    if 'user_id' not in session:
        return None
    return get_db().execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()


@app.context_processor
def common():
    return {'user': current_user(), 'year': datetime.now().year,
            'STATUSES': STATUSES}


@app.template_filter('ru_dt')
def ru_dt(value):
    try:
        return datetime.strptime(value, '%Y-%m-%dT%H:%M').strftime('%d.%m.%Y %H:%M')
    except (ValueError, TypeError):
        return value


@app.template_filter('money')
def money(value):
    return f'{value:,}'.replace(',', ' ') + ' ₽'


def car_rows():
    return get_db().execute('SELECT * FROM cars ORDER BY price').fetchall()


@app.route('/')
def index():
    top = get_db().execute(
        'SELECT * FROM cars WHERE car_class = "бизнес" ORDER BY price DESC LIMIT 3').fetchall()
    return render_template('index.html', top=top)


@app.route('/cars')
def cars():
    car_class = request.args.get('class', '')
    body = request.args.get('body', '')
    q = request.args.get('q', '').strip()
    sql = 'SELECT * FROM cars WHERE 1 = 1'
    params = []
    if car_class in CLASSES:
        sql += ' AND car_class = ?'
        params.append(car_class)
    if body in BODIES:
        sql += ' AND body_type = ?'
        params.append(body)
    if q:
        sql += ' AND (name LIKE ? OR description LIKE ?)'
        params += [f'%{q}%', f'%{q}%']
    sql += ' ORDER BY price'
    rows = get_db().execute(sql, params).fetchall()
    return render_template('cars.html', rows=rows, car_class=car_class, body=body, q=q,
                           classes=CLASSES, bodies=BODIES)


@app.route('/cars/<int:car_id>')
def car(car_id):
    row = get_db().execute('SELECT * FROM cars WHERE id = ?', (car_id,)).fetchone()
    if row is None:
        return redirect(url_for('cars'))
    return render_template('car.html', car=row, pickups=PICKUPS, payments=PAYMENTS)


@app.route('/register', methods=['GET', 'POST'])
def register():
    errors = {}
    values = {'login': '', 'fio': '', 'phone': '', 'email': ''}
    if request.method == 'POST':
        values = {k: request.form.get(k, '').strip() for k in values}
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')

        if not LOGIN_RE.match(values['login']):
            errors['login'] = 'Логин: только латиница и цифры, не менее 6 символов'
        elif get_db().execute('SELECT 1 FROM users WHERE login = ?', (values['login'],)).fetchone():
            errors['login'] = 'Этот логин уже занят'

        if len(password) < 8:
            errors['password'] = 'Пароль должен содержать не менее 8 символов'
        elif password != password2:
            errors['password2'] = 'Пароли не совпадают'

        if not FIO_RE.match(values['fio']) or len(values['fio'].split()) < 2:
            errors['fio'] = 'ФИО: кириллица и пробелы, укажите фамилию и имя'

        if not PHONE_RE.match(values['phone']):
            errors['phone'] = 'Телефон в формате 8(XXX)XXX-XX-XX'

        if not EMAIL_RE.match(values['email']):
            errors['email'] = 'Некорректный адрес электронной почты'
        elif get_db().execute('SELECT 1 FROM users WHERE email = ?', (values['email'],)).fetchone():
            errors['email'] = 'Пользователь с такой почтой уже зарегистрирован'

        if not errors:
            db = get_db()
            db.execute('INSERT INTO users (login, password_hash, fio, phone, email, is_admin, created_at) '
                       'VALUES (?, ?, ?, ?, ?, 0, ?)',
                       (values['login'], generate_password_hash(password), values['fio'],
                        values['phone'], values['email'], now()))
            db.commit()
            flash('Пользователь создан. Войдите в систему', 'success')
            return redirect(url_for('login'))
    return render_template('register.html', errors=errors, values=values)


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    login_value = ''
    if request.method == 'POST':
        login_value = request.form.get('login', '').strip()
        password = request.form.get('password', '')
        row = get_db().execute('SELECT * FROM users WHERE login = ?', (login_value,)).fetchone()
        if row is None:
            error = 'Пользователь с таким логином не найден'
        elif not check_password_hash(row['password_hash'], password):
            error = 'Неверный пароль'
        else:
            session.clear()
            session['user_id'] = row['id']
            session['is_admin'] = bool(row['is_admin'])
            parts = row['fio'].split()
            name = parts[1] if len(parts) > 2 else row['fio']
            flash(f'Добро пожаловать, {name}!', 'success')
            return redirect(url_for('admin_panel') if row['is_admin'] else url_for('cabinet'))
    return render_template('login.html', error=error, login_value=login_value)


@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))


@app.route('/booking', methods=['POST'])
def booking():
    if not current_user():
        flash('Чтобы оформить заявку, войдите в систему', 'error')
        return redirect(url_for('login'))
    car_id = request.form.get('car_id', type=int)
    car_row = get_db().execute('SELECT * FROM cars WHERE id = ?', (car_id,)).fetchone()
    if car_row is None:
        return redirect(url_for('cars'))
    start_at = request.form.get('start_at', '')
    pickup = request.form.get('pickup', '')
    payment = request.form.get('payment', '')
    address = request.form.get('address', '').strip()

    try:
        start_dt = datetime.strptime(start_at, '%Y-%m-%dT%H:%M')
    except ValueError:
        start_dt = None
    if start_dt is None or start_dt < datetime.now():
        flash('Укажите дату и время начала аренды — не раньше текущего момента', 'error')
        return redirect(url_for('car', car_id=car_id))
    if pickup not in PICKUPS or payment not in PAYMENTS:
        flash('Выберите способ получения и способ оплаты', 'error')
        return redirect(url_for('car', car_id=car_id))
    if pickup == PICKUPS[1] and len(address) < 5:
        flash('Для доставки укажите адрес', 'error')
        return redirect(url_for('car', car_id=car_id))

    db = get_db()
    db.execute('INSERT INTO applications (user_id, car_id, start_at, pickup, address, payment, created_at) '
               'VALUES (?, ?, ?, ?, ?, ?, ?)',
               (session['user_id'], car_id, start_at, pickup, address or None, payment, now()))
    db.commit()
    flash('Заявка отправлена администратору', 'success')
    return redirect(url_for('cabinet'))


@app.route('/cabinet')
def cabinet():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    rows = get_db().execute('''
        SELECT a.*, c.name AS car_name, c.price, c.image
        FROM applications a JOIN cars c ON c.id = a.car_id
        WHERE a.user_id = ? ORDER BY a.id DESC''', (user['id'],)).fetchall()
    return render_template('cabinet.html', rows=rows)


@app.route('/admin')
def admin_panel():
    user = current_user()
    if not user or not user['is_admin']:
        flash('Раздел доступен только администратору', 'error')
        return redirect(url_for('login'))

    status = request.args.get('status', '')
    q = request.args.get('q', '').strip()
    order = request.args.get('order', 'desc')
    page = max(request.args.get('page', 1, type=int), 1)
    per_page = 8

    where = ' WHERE 1 = 1'
    params = []
    if status in STATUSES:
        where += ' AND a.status = ?'
        params.append(status)
    if q:
        where += ' AND (u.login LIKE ? OR c.name LIKE ? OR u.fio LIKE ?)'
        params += [f'%{q}%'] * 3

    db = get_db()
    total = db.execute(f'SELECT COUNT(*) FROM applications a '
                       f'JOIN users u ON u.id = a.user_id JOIN cars c ON c.id = a.car_id' + where,
                       params).fetchone()[0]
    pages = max((total + per_page - 1) // per_page, 1)
    page = min(page, pages)
    direction = 'DESC' if order == 'desc' else 'ASC'
    rows = db.execute(f'''
        SELECT a.*, u.login, u.fio, u.phone, c.name AS car_name, c.price
        FROM applications a
        JOIN users u ON u.id = a.user_id
        JOIN cars c ON c.id = a.car_id''' + where +
        f' ORDER BY a.id {direction} LIMIT ? OFFSET ?',
        params + [per_page, (page - 1) * per_page]).fetchall()

    stats = {s: db.execute('SELECT COUNT(*) FROM applications WHERE status = ?', (s,)).fetchone()[0]
             for s in STATUSES}
    stats['all'] = db.execute('SELECT COUNT(*) FROM applications').fetchone()[0]

    return render_template('admin.html', rows=rows, stats=stats, page=page, pages=pages,
                           status=status, q=q, order=order, total=total)


@app.route('/admin/status/<int:app_id>', methods=['POST'])
def admin_status(app_id):
    user = current_user()
    if not user or not user['is_admin']:
        return redirect(url_for('login'))
    status = request.form.get('status', '')
    if status in STATUSES:
        db = get_db()
        db.execute('UPDATE applications SET status = ? WHERE id = ?', (status, app_id))
        db.commit()
        flash(f'Статус заявки №{app_id} изменён на «{status}»', 'success')
    return redirect(request.form.get('next') or url_for('admin_panel'))


init_db()

if __name__ == '__main__':
    app.run(debug=True)
