from flask import Flask, render_template, request,abort ,url_for, redirect, flash,send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user
from formsValidation import RegisterForm,LoginForm
from flask_login import LoginManager
from flask import send_from_directory
login_manager = LoginManager()
app = Flask(__name__)
app.config['SECRET_KEY'] = 'GDUGUH)W)DIWWDI'
login_manager.init_app(app)
# CREATE DATABASE


class Base(DeclarativeBase):
    pass


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)

# CREATE TABLE IN DB


class User(db.Model,UserMixin):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(1000))


with app.app_context():
    db.create_all()



@app.route('/')
def home():
    return render_template("index.html")

@app.route('/welcome')
def welcome():
    return render_template("index.html")
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/register',methods=['GET', 'POST'])
def register():
    registerForm = RegisterForm()
    if registerForm.validate_on_submit():
        user=User(email=registerForm.email.data,
                  name=registerForm.name.data,
                  password=generate_password_hash(registerForm.password.data))
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template("register.html", form=registerForm)


@app.route('/login',methods=['GET', 'POST'])
def login():
    loginForm = LoginForm()
    if loginForm.validate_on_submit():
        # Login and validate the user.
        # user should be an instance of your `User` class
        user=User.query.filter_by(email=loginForm.email.data).first()
        if user and check_password_hash(user.password, loginForm.password.data):
            login_user(user)
            flash('Logged in successfully.', 'success')
            next = request.args.get('next')
            return redirect(next or url_for('secrets'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')


        # url_has_allowed_host_and_scheme should check if the url is safe
        # for redirects, meaning it matches the request host.
        # See Django's url_has_allowed_host_and_scheme for an example.
        # if not url_has_allowed_host_and_scheme(next, request.host):
        #     return abort(400)

    return render_template('login.html', form=loginForm)


@app.route('/secrets')
@login_required
def secrets():
    return render_template("secrets.html")


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/download')
@login_required
def download():
    # file=send_from_directory(directory='static/files', filename='cheat_sheet.pdf')
    return send_from_directory(directory='static/files', path='cheat_sheet.pdf')


if __name__ == "__main__":
    app.run(debug=True)
