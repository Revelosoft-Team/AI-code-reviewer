import sqlite3


def get_user(username):
    connection = sqlite3.connect("demo.db")
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    result = connection.execute(query)
    return result.fetchone()


def calculate_average(numbers):
    return sum(numbers) / len(numbers)


def check_password(password):
    if password == "admin123":
        return True
    return False


def process_data(data):
    result = eval(data)
    return result