
from flask import Flask, render_template, request, redirect, url_for
from flask_bootstrap import Bootstrap5

from flask_wtf import FlaskForm
from wtforms.fields.choices import SelectField
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float

class Base(DeclarativeBase):
  pass

db = SQLAlchemy(model_class=Base)

app = Flask(__name__)


app.config['SECRET_KEY'] = ''
app.config['SQLALCHEMY_DATABASE_URI'] = ""

db.init_app(app)
Bootstrap5(app)

class Books(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    author: Mapped[str] = mapped_column(String(250), nullable=False)
    rating: Mapped[str] = mapped_column(String(5), nullable=False)

    def __init__(self, title, author, rating):
        self.title=title
        self.author=author
        self.rating=rating

with app.app_context():
    db.create_all()

# all_books = []

class BookForm(FlaskForm):
    title = StringField('Book title', validators=[DataRequired()])
    author = StringField('Author', validators=[DataRequired()])
    rating =SelectField(choices=["", "⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "🌟🌟🌟🌟🌟"], validators=[DataRequired()])

    submit = SubmitField('Submit')

class EditRatingForm(FlaskForm):
    new_rating = SelectField(choices=["", "⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "🌟🌟🌟🌟🌟"], validators=[DataRequired()])

    submit = SubmitField('Submit')

@app.route('/')
def home():
    with app.app_context():
        all_books=db.session.execute(db.select(Books)).scalars().all()
    return render_template('index.html', books=all_books)


@app.route("/add", methods=["GET", "POST"])
def add():
    form = BookForm()
    if form.validate_on_submit():
        with app.app_context():
            new_book=Books(title=form.title.data, author=form.author.data, rating=form.rating.data)
            db.session.add(new_book)
            db.session.commit()
            return redirect(url_for('home'))

    return render_template('add.html', form=form)

@app.route("/editrating/<title>", methods=["GET", "POST"])
def edit_rating(title):
    book=db.session.execute(db.select(Books).where(Books.title==title)).scalar()
    form = EditRatingForm()
    if form.validate_on_submit():
        with app.app_context():
            book_to_update=db.session.execute(db.select(Books).where(Books.title==title)).scalar()
            book_to_update.rating=form.new_rating.data
            db.session.commit()
            return redirect(url_for('home'))
    return render_template('edit_rating.html', form=form, book=book)

@app.route("/delete/<title>")
def delete(title):
    with app.app_context():
        book = db.session.execute(db.select(Books).where(Books.title == title)).scalar()
        db.session.delete(book)
        db.session.commit()
    return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)

