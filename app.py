
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from dotenv import load_dotenv
import os

load_dotenv()

mongo = PyMongo()


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["MONGO_URI"] = os.getenv("MONGO_URI")
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    if test_config:
        app.config.update(test_config)

    mongo.init_app(app)
    @app.route('/health', methods=['GET'])
    def health():
        try:
            mongo.db.command("ping")
            return jsonify({
                "status": "healthy",
                "mongodb": "connected"
            }), 200

        except Exception:
            return jsonify({
                "status": "unhealthy",
                "mongodb": "disconnected"
            }), 503

    @app.route('/')
    def index():
        students = mongo.db.students.find()
        return render_template('index.html', students=students)

    @app.route('/add', methods=['GET', 'POST'])
    def add_student():
        if request.method == 'POST':
            name = request.form['name']
            email = request.form['email']
            course = request.form['course']

            mongo.db.students.insert_one({
                "name": name,
                "email": email,
                "course": course
            })
            return redirect(url_for('index'))

        return render_template('add_student.html')

    @app.route('/update/<student_id>', methods=['GET', 'POST'])
    def update_student(student_id):
        if not ObjectId.is_valid(student_id):
            abort(400)
        student = mongo.db.students.find_one(
            {"_id": ObjectId(student_id)}
        )

        if student is None:
            abort(404)

        if request.method == 'POST':
            new_name = request.form['name']
            new_email = request.form['email']
            new_course = request.form['course']

            mongo.db.students.update_one(
                {"_id": ObjectId(student_id)},
                {"$set": {
                    "name": new_name,
                    "email": new_email,
                    "course": new_course
                }}
            )
            return redirect(url_for('index'))

        return render_template('update_student.html', student=student)

    @app.route('/delete/<student_id>')
    def delete_student(student_id):
        if not ObjectId.is_valid(student_id):
            abort(400)
        result = mongo.db.students.delete_one(
            {"_id": ObjectId(student_id)}
        )

        if result.deleted_count == 0:
            abort(404)
        return redirect(url_for('index'))

    return app


app = create_app()


if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=True, port=5000)
