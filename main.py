from flask import Flask, render_template, request, redirect, url_for, flash
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from bson.errors import InvalidId

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change_this_to_secret_in_prod'
app.config['MONGO_URI'] = 'mongodb+srv://jenadyn_db_user:lUaL3PVnvKi4om9a@cluster0.iw7vwdn.mongodb.net/todo_db?retryWrites=true&w=majority'

mongo = PyMongo(app)


@app.route('/')
def index():
    todos = mongo.db.todos.find().sort('_id', -1)
    todos = [{**t, '_id': str(t['_id'])} for t in todos]
    return render_template('index.html', todos=todos)


@app.route('/add', methods=['POST'])
def add():
    title = request.form.get('title', '').strip()
    if not title:
        flash('Нельзя добавить пустую задачу', 'warning')
        return redirect(url_for('index'))

    mongo.db.todos.insert_one({'title': title, 'done': False})
    flash('Задача добавлена', 'success')
    return redirect(url_for('index'))


@app.route('/toggle/<todo_id>', methods=['POST'])
def toggle(todo_id):
    try:
        _id = ObjectId(todo_id)
    except InvalidId:
        flash('Некорректный ID задачи', 'danger')
        return redirect(url_for('index'))

    todo = mongo.db.todos.find_one({'_id': _id})
    if not todo:
        flash('Задача не найдена', 'danger')
        return redirect(url_for('index'))

    mongo.db.todos.update_one({'_id': _id}, {'$set': {'done': not todo['done']}})
    return redirect(url_for('index'))


@app.route('/delete/<todo_id>', methods=['POST'])
def delete(todo_id):
    try:
        _id = ObjectId(todo_id)
    except InvalidId:
        flash('Некорректный ID задачи', 'danger')
        return redirect(url_for('index'))

    mongo.db.todos.delete_one({'_id': _id})
    flash('Задача удалена', 'info')
    return redirect(url_for('index'))


@app.route('/edit/<todo_id>', methods=['GET', 'POST'])
def edit(todo_id):
    try:
        _id = ObjectId(todo_id)
    except InvalidId:
        flash('Некорректный ID задачи', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        new_title = request.form.get('title', '').strip()
        if not new_title:
            flash('Название не может быть пустым', 'warning')
            return redirect(url_for('edit', todo_id=todo_id))

        mongo.db.todos.update_one({'_id': _id}, {'$set': {'title': new_title}})
        flash('Задача обновлена', 'success')
        return redirect(url_for('index'))

    todo = mongo.db.todos.find_one({'_id': _id})
    if not todo:
        flash('Задача не найдена', 'danger')
        return redirect(url_for('index'))

    todos = mongo.db.todos.find().sort('_id', -1)
    todos = [{**t, '_id': str(t['_id'])} for t in todos]
    return render_template('index.html', todos=todos, edit_id=str(todo['_id']), edit_title=todo['title'])


if __name__ == '__main__':
    app.run()
