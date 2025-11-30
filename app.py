from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, SelectField, TextAreaField, RadioField, BooleanField
from wtforms.validators import DataRequired, Email
import json
import os
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Настройки почты - ДЕМО-РЕЖИМ (без реальной отправки)
app.config['MAIL_ENABLED'] = True  # Поставьте True для реальной отправки| False для сохранения в /application
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'turuk2021nas@gmail.com'  # Замените на свой
app.config['MAIL_PASSWORD'] = 'esag tvfb zybv jntq'  # Замените на свой
app.config['MAIL_DEFAULT_SENDER'] = 'mars-mission@example.com'


# Форма для отбора астронавтов
class AstronautForm(FlaskForm):
    last_name = StringField('Фамилия', validators=[DataRequired()])
    first_name = StringField('Имя', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    education = SelectField('Образование', choices=[
        ('', 'Выберите образование'),
        ('secondary', 'Среднее'),
        ('higher', 'Высшее'),
        ('postgraduate', 'Аспирантура')
    ], validators=[DataRequired()])
    profession = SelectField('Основная профессия', choices=[
        ('engineer_researcher', 'Инженер-исследователь'),
        ('pilot', 'Пилот'),
        ('builder', 'Строитель'),
        ('exobiologist', 'Экзобиолог'),
        ('doctor', 'Врач'),
        ('terraforming_engineer', 'Инженер по терраформированию'),
        ('climatologist', 'Климатолог'),
        ('radiation_specialist', 'Специалист по радиационной защите'),
        ('astrogeologist', 'Астрогеолог'),
        ('glaciologist', 'Гляциолог'),
        ('life_support_engineer', 'Инженер жизнеобеспечения'),
        ('meteorologist', 'Метеоролог'),
        ('rover_operator', 'Оператор марсохода'),
        ('cyber_engineer', 'Киберинженер'),
        ('navigator', 'Штурман'),
        ('drone_pilot', 'Пилот дронов')
    ], validators=[DataRequired()])
    gender = RadioField('Пол', choices=[('male', 'Мужской'), ('female', 'Женский')], validators=[DataRequired()])
    motivation = TextAreaField('Мотивация', validators=[DataRequired()])
    stay_on_mars = BooleanField('Готовы ли остаться на Марсе?')
    photo = FileField('Фото', validators=[FileAllowed(['jpg', 'png', 'jpeg'], 'Только изображения!')])


# Разрешенные расширения для изображений
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Функция отправки email (режим демо)
def send_application_email(form_data, photo_file=None):
    if not app.config['MAIL_ENABLED']:
        # Демо-режим: сохраняем данные в файл вместо отправки
        return save_application_to_file(form_data, photo_file)

    try:
        # Реальный режим отправки
        msg = MIMEMultipart()
        msg['From'] = app.config['MAIL_DEFAULT_SENDER']
        msg['To'] = form_data['email']
        msg['Subject'] = 'Заявка на участие в миссии колонизации Марса'

        # Текст письма
        body = f"""
        Новая заявка на участие в миссии колонизации Марса

        Личная информация:
        - Фамилия: {form_data['last_name']}
        - Имя: {form_data['first_name']}
        - Email: {form_data['email']}
        - Образование: {form_data['education']}
        - Основная профессия: {form_data['profession']}
        - Пол: {form_data['gender']}
        - Готов остаться на Марсе: {'Да' if form_data['stay_on_mars'] else 'Нет'}

        Мотивация:
        {form_data['motivation']}

        ---
        Это автоматическое сообщение от системы отбора кандидатов Mars Colonization Mission.
        """

        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        # Прикрепляем фото если есть
        if photo_file and photo_file.filename:
            filename = secure_filename(photo_file.filename)
            attachment = MIMEBase('application', 'octet-stream')
            attachment.set_payload(photo_file.read())
            encoders.encode_base64(attachment)
            attachment.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            msg.attach(attachment)
            photo_file.seek(0)

        # Отправляем письмо
        with smtplib.SMTP(app.config['MAIL_SERVER'], app.config['MAIL_PORT']) as server:
            server.starttls()
            server.login(app.config['MAIL_USERNAME'], app.config['MAIL_PASSWORD'])
            server.send_message(msg)

        return True
    except Exception as e:
        print(f"Ошибка отправки email: {str(e)}")
        return False


# Функция сохранения заявки в файл (для демо-режима)
def save_application_to_file(form_data, photo_file=None):
    try:
        # Создаем папку для заявок если её нет
        applications_dir = 'applications'
        os.makedirs(applications_dir, exist_ok=True)

        # Сохраняем данные в текстовый файл
        timestamp = random.randint(1000, 9999)
        filename = f"application_{timestamp}.txt"
        filepath = os.path.join(applications_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("ЗАЯВКА НА УЧАСТИЕ В МИССИИ КОЛОНИЗАЦИИ МАРСА\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Фамилия: {form_data['last_name']}\n")
            f.write(f"Имя: {form_data['first_name']}\n")
            f.write(f"Email: {form_data['email']}\n")
            f.write(f"Образование: {form_data['education']}\n")
            f.write(f"Профессия: {form_data['profession']}\n")
            f.write(f"Пол: {form_data['gender']}\n")
            f.write(f"Готов остаться на Марсе: {'Да' if form_data['stay_on_mars'] else 'Нет'}\n\n")
            f.write(f"Мотивация:\n{form_data['motivation']}\n")

        # Сохраняем фото если есть
        if photo_file and photo_file.filename:
            photo_filename = f"photo_{timestamp}_{secure_filename(photo_file.filename)}"
            photo_path = os.path.join(applications_dir, photo_filename)
            photo_file.save(photo_path)
            photo_file.seek(0)

        print(f"Заявка сохранена в файл: {filepath}")
        return True
    except Exception as e:
        print(f"Ошибка сохранения заявки: {str(e)}")
        return False


# Загрузка данных экипажа
def load_crew():
    try:
        with open('members/crew.json', 'r', encoding='utf-8') as f:
            crew_data = json.load(f)

        for member in crew_data:
            photo_name = member['photo']
            photo_path = os.path.join('members/photo', photo_name)

            if not os.path.exists(photo_path):
                for file in os.listdir('members/photo'):
                    if file.startswith(photo_name.split('.')[0] + '.'):
                        member['photo'] = file
                        break

        return crew_data
    except FileNotFoundError:
        crew_data = [
            {"first_name": "Иван", "last_name": "Петров", "photo": "1.jpg", "specialties": ["Пилот", "Инженер"]},
            {"first_name": "Мария", "last_name": "Сидорова", "photo": "2.jpg", "specialties": ["Врач", "Биолог"]},
            {"first_name": "Алексей", "last_name": "Козлов", "photo": "3.jpeg",
             "specialties": ["Инженер-исследователь", "Программист"]},
            {"first_name": "Елена", "last_name": "Новикова", "photo": "4.jpg", "specialties": ["Геолог", "Химик"]},
            {"first_name": "Дмитрий", "last_name": "Морозов", "photo": "5.jpg",
             "specialties": ["Строитель", "Архитектор"]},
            {"first_name": "Ольга", "last_name": "Волкова", "photo": "6.jpg", "specialties": ["Психолог", "Социолог"]},
            {"first_name": "Сергей", "last_name": "Павлов", "photo": "7.jpg", "specialties": ["Физик", "Математик"]},
            {"first_name": "Анна", "last_name": "Лебедева", "photo": "8.png", "specialties": ["Ботаник", "Эколог"]},
            {"first_name": "Михаил", "last_name": "Соколов", "photo": "9.jpg",
             "specialties": ["Энергетик", "Электрик"]},
            {"first_name": "Наталья", "last_name": "Кузнецова", "photo": "10.jpg",
             "specialties": ["Метеоролог", "Климатолог"]}
        ]
        with open('members/crew.json', 'w', encoding='utf-8') as f:
            json.dump(crew_data, f, ensure_ascii=False, indent=2)
        return crew_data


# Маршруты
@app.route('/member_photo/<filename>')
def member_photo(filename):
    return send_from_directory('members/photo', filename)


@app.route('/emblem/<filename>')
def emblem(filename):
    return send_from_directory('static/images/emblems', filename)


@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html', title='Добро пожаловать!')


@app.route('/list_prof/<list_type>')
def list_prof(list_type):
    professions = [
        "Инженер-исследователь", "Пилот", "Строитель", "Экзобиолог", "Врач",
        "Инженер по терраформированию", "Климатолог", "Специалист по радиационной защите",
        "Астрогеолог", "Гляциолог", "Инженер жизнеобеспечения", "Метеоролог",
        "Оператор марсохода", "Киберинженер", "Штурман", "Пилот дронов"
    ]
    return render_template('list_prof.html', title='Список профессий',
                           professions=professions, list_type=list_type)


@app.route('/distribution')
def distribution():
    crew = load_crew()
    return render_template('distribution.html', title='Размещение', crew=crew)


@app.route('/member/<int:number>')
def member(number):
    crew = load_crew()
    if number < 1 or number > len(crew):
        return "Член экипажа не найден", 404
    member_data = crew[number - 1]
    return render_template('member.html', title='Член экипажа', member=member_data)


@app.route('/member/random')
def random_member():
    crew = load_crew()
    random_member_data = random.choice(crew)
    return render_template('member.html', title='Член экипажа',
                           member=random_member_data, random_mode=True)


@app.route('/room/<sex>/<int:age>')
def room(sex, age):
    emblem_file = 'young.png' if age < 21 else 'adult.png'
    wall_color = 'Розовый' if sex == 'female' else 'Голубой'

    return render_template('room.html', title='Оформление каюты',
                           sex=sex, age=age, emblem_file=emblem_file, wall_color=wall_color)


@app.route('/astronaut_selection', methods=['GET', 'POST'])
def astronaut_selection():
    form = AstronautForm()
    if form.validate_on_submit():
        try:
            # Подготавливаем данные для отправки
            form_data = {
                'last_name': form.last_name.data,
                'first_name': form.first_name.data,
                'email': form.email.data,
                'education': dict(form.education.choices).get(form.education.data),
                'profession': dict(form.profession.choices).get(form.profession.data),
                'gender': dict(form.gender.choices).get(form.gender.data),
                'motivation': form.motivation.data,
                'stay_on_mars': form.stay_on_mars.data
            }

            # Отправляем email или сохраняем в файл
            success = send_application_email(form_data, form.photo.data)

            if success:
                if app.config['MAIL_ENABLED']:
                    flash('✅ Ваша заявка успешно отправлена! Проверьте вашу электронную почту.', 'success')
                else:
                    flash('✅ Заявка успешно сохранена! (Демо-режим)', 'success')
            else:
                flash('❌ Ошибка при отправке заявки. Попробуйте позже.', 'error')

            return redirect(url_for('index'))

        except Exception as e:
            flash(f'❌ Произошла ошибка: {str(e)}', 'error')

    return render_template('astronaut_selection.html', title='Запись добровольцем', form=form)


@app.route('/galery', methods=['GET', 'POST'])
def galery():
    images = []

    gallery_path = 'static/images'
    if os.path.exists(gallery_path):
        for file in sorted(os.listdir(gallery_path)):
            if allowed_file(file) and not file.startswith('emblems'):
                images.append({
                    'src': url_for('static', filename=f'images/{file}'),
                    'alt': f'Марсианский ландшафт {len(images) + 1}',
                    'filename': file
                })

    if request.method == 'POST':
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                if allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    base, ext = os.path.splitext(filename)
                    counter = 1
                    while os.path.exists(os.path.join(gallery_path, filename)):
                        filename = f"{base}_{counter}{ext}"
                        counter += 1

                    file_path = os.path.join(gallery_path, filename)
                    file.save(file_path)
                    flash(f'Изображение {filename} успешно загружено!', 'success')
                    return redirect(url_for('galery'))
                else:
                    flash('Недопустимый формат файла. Разрешены: png, jpg, jpeg, gif, bmp', 'error')

    return render_template('galery.html', title='Галерея', images=images)


@app.route('/delete_image/<filename>', methods=['POST'])
def delete_image(filename):
    try:
        file_path = os.path.join('static/images', secure_filename(filename))
        if os.path.exists(file_path):
            os.remove(file_path)
            flash(f'Изображение {filename} удалено!', 'success')
        else:
            flash('Файл не найден!', 'error')
    except Exception as e:
        flash(f'Ошибка при удалении файла: {str(e)}', 'error')

    return redirect(url_for('galery'))


if __name__ == '__main__':
    # Создаем необходимые папки
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('static/images', exist_ok=True)
    os.makedirs('static/images/emblems', exist_ok=True)
    os.makedirs('members/photo', exist_ok=True)
    os.makedirs('applications', exist_ok=True)

    print("Сервер запущен на http://127.0.0.1:8080")
    print("Режим отправки email:", "ВКЛЮЧЕН" if app.config['MAIL_ENABLED'] else "ВЫКЛЮЧЕН (демо-режим)")
    print("Заявки сохраняются в папку: applications/")

    app.run(host='127.0.0.1', port=8080, debug=True)