import time



# def my_decorator(func):
#     def wrapper():
#         print("Before the function call")
#         func()
#         print("After the function call")
#     return wrapper

# @my_decorator
# def say_hello():
#     print("Hello, World!")

# say_hello()



# def my_decorator(func):
#     def wrapper(*args, **kwargs):
#         print("Before the function call")
#         result = func(*args, **kwargs)
#         print("After the function call")
#         return result
#     return wrapper

# @my_decorator
# def add(a, b):
#     return a + b

# print(add(3, 5))

# def timer_decorator(func):
#     def wrapper(*args, **kwargs):
#         start = time.time()
#         result = func(*args, **kwargs)
#         end = time.time()
#         print(f"Execution time: {end - start:.2f} seconds")
#         return result
#     return wrapper

# @timer_decorator
# def slow_function():
#     time.sleep(2)
#     print("Function finished")

# slow_function()





# def authenticate(user_role):
#     # actual decorator function because it takes the function to be decorated as an argument
#     def decorator(func):
#         def wrapper(*args, **kwargs):
#             if user_role != "admin":
#                 print("Access Denied!")
#                 return
#             return func(*args, **kwargs)
#         return wrapper
#     return decorator

# @authenticate("admin")
# def delete_database():
#     print("Database Deleted!")

# delete_database()  # Works

# @authenticate("guest")
# def delete_database():
#     print("Database Deleted!")

# delete_database()  # Access Denied!
