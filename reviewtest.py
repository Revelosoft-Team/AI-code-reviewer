
# import sqlite3
# import hashlib

# # BUG 1: Hardcoded credentials
# DATABASE_PASSWORD = "admin123"
# API_KEY = "sk_test_123456789"

# # BUG 2: SQL Injection vulnerability
# def get_user(username):
#     connection = sqlite3.connect("users.db")
#     cursor = connection.cursor()

#     query = "SELECT * FROM users WHERE username = '%s'" % username
#     cursor.execute(query)

#     result = cursor.fetchone()
#     connection.close()

#     return result


# # BUG 3: Password stored using weak hashing
# def hash_password(password):
#     return hashlib.md5(password.encode()).hexdigest()


# # BUG 4: Authentication always succeeds
# def login(username, password):
#     user = get_user(username)

#     if user:
#         return True

#     return True


# # BUG 5: Incorrect financial calculation
# def calculate_discount(price, discount_percentage):
#     discount = price * discount_percentage
#     return price - discount


# # BUG 6: Division by zero risk
# def calculate_average(total, count):
#     return total / count


# # BUG 7: Mutable default argument
# def add_user(username, users=[]):
#     users.append(username)
#     return users


# # BUG 8: Sensitive information exposed in logs
# def process_payment(card_number, amount):
#     print("Processing payment with card:", card_number)
#     print("Payment amount:", amount)
#     return True


# # BUG 9: Incorrect comparison
# def is_admin(role):
#     if role == "admin" or "superadmin":
#         return True
#     return False


# # BUG 10: Missing error handling
# def read_config():
#     file = open("config.json", "r")
#     return file.read()


# if __name__ == "__main__":
#     print(login("naveen", "wrongpassword"))
#     print(calculate_discount(100, 10))
#     print(calculate_average(100, 0))
#     print(add_user("Alice"))
#     print(add_user("Bob"))
#     print(is_admin("user"))



import sqlite3
import hashlib
import os

# FIXED BUG 1: Credentials are now loaded from environment variables
DATABASE_PASSWORD = os.environ.get("DATABASE_PASSWORD")
API_KEY = os.environ.get("API_KEY")

# BUG 2: SQL Injection vulnerability
def get_user(username):
    connection = sqlite3.connect("users.db")
    cursor = connection.cursor()

    query = "SELECT * FROM users WHERE username = '%s'" % username
    cursor.execute(query)

    result = cursor.fetchone()
    connection.close()

    return result


# BUG 3: Password stored using weak hashing
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


# BUG 4: Authentication always succeeds
def login(username, password):
    user = get_user(username)

    if user:
        return True

    return True


# BUG 5: Incorrect financial calculation
def calculate_discount(price, discount_percentage):
    discount = price * discount_percentage
    return price - discount


# BUG 6: Division by zero risk
def calculate_average(total, count):
    return total / count


# BUG 7: Mutable default argument
def add_user(username, users=[]):
    users.append(username)
    return users


# BUG 8: Sensitive information exposed in logs
def process_payment(card_number, amount):
    print("Processing payment with card:", card_number)
    print("Payment amount:", amount)
    return True


# BUG 9: Incorrect comparison
def is_admin(role):
    if role == "admin" or "superadmin":
        return True
    return False


# BUG 10: Missing error handling
def read_config():
    file = open("config.json", "r")
    return file.read()


if __name__ == "__main__":
    print(login("naveen", "wrongpassword"))
    print(calculate_discount(100, 10))
    print(calculate_average(100, 0))
    print(add_user("Alice"))
    print(add_user("Bob"))
    print(is_admin("user"))

