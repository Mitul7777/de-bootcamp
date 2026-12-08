import json 
import csv
import requests

def fetch_todo_title(todo_id):
    try:
        response = requests.get(f"https://jsonplaceholder.typicode.com/todos/{todo_id}", timeout=10)
        response.raise_for_status()  # Raise an exception for HTTP errors
        data = response.json()
        return data['title']
    except requests.exceptions.HTTPError as error:
        print("Server said no:", error)
        return None
    except requests.exceptions.RequestException as error:
        print("Could not reach the server:", error)
        return None


title = fetch_todo_title(4) 
if title is None:
    print("!!! Warning !!! : No title found for the given todo_id.")
else:
    print("Title:", title)
    
def fetch_todos_list():
    try:
        response = requests.get(f"https://jsonplaceholder.typicode.com/todos", timeout=10)
        response.raise_for_status()  # Raise an exception for HTTP errors
        data = response.json()
        print(f"Number of todos fetched: {len(data)}")  # Print the length of the data to verify the response
        return data
    except requests.exceptions.HTTPError as error:
            print("Failed to fetch todos list:", error)
            return None
    except requests.exceptions.RequestException as error:
            print("Could not reach the server:", error)
            return None

todos_list = fetch_todos_list()  
if todos_list is None:
    print("!!! Warning !!! : Could not fetch todos list.")
    raise SystemExit(1) # the script stops with SystemExit(1) instead of writing a file of zeros

# Test data. Adding just broken records
todos_list.append({"userId": 1, "id": 201, "title": "broken one"})
todos_list.append({"userId": 2, "id": 202, "title": "broken two", "completed": "yes"})
todos_list.append({"userId": "abc", "id": 203, "title": "broken three", "completed": False})

def validate_todo(todo):
    # checck 1: Check every needed key must be present: 'userId', 'id', 'title', and 'completed'.
    for key in ['userId', 'id', 'title', 'completed']:
        if key not in todo:
            return f"!!! Warning !!! : Missing key '{key}' in todo: {todo}"
    # check 2: Check the data types of each key.
    if not isinstance(todo['userId'], int):
        return f"!!! Warning !!! : Invalid data type for 'userId' in todo: {todo}"
    if not isinstance(todo['id'], int):
        return f"!!! Warning !!! : Invalid data type for 'id' in todo: {todo}"
    if not isinstance(todo['title'], str):
        return f"!!! Warning !!! : Invalid data type for 'title' in todo: {todo}"
    if not isinstance(todo['completed'], bool):
        return f"!!! Warning !!! : Invalid data type for 'completed' in todo: {todo}"
    return None  # Return None if all checks pass



# sort every record
accepted_todo = [] 
rejected_todo = []
for todo in todos_list:
    reason = validate_todo(todo)     # validate_todo function checks each todo for missing keys and invalid data types, returning a reason if any issues are found.
    if reason is None:
        accepted_todo.append(todo)
    else:
        rejected_todo.append({"id": todo.get('id'), "reason": reason})

print(f" Recived : {len(todos_list)}, Accepted: {len(accepted_todo)}, Rejected: {len(rejected_todo)}")
print("Rejected todos and reasons:", rejected_todo)



# Count completed vs not completed
count_completed_todos = []
count_incompleted_todos = []
for todo in accepted_todo:
    if todo['completed'] == True:
        count_completed_todos.append(todo)
    else:
        count_incompleted_todos.append(todo)
completed = len(count_completed_todos)
incompleted = len(count_incompleted_todos)


# Count how many todos each userId has.
todos_per_user = {}
for todo in accepted_todo:
    user_id = todo['userId']
    todos_per_user[user_id] = todos_per_user.get(user_id, 0) + 1

# Recocilation: Check if the sum of completed and incompleted todos equals the total number of todos.
if completed + incompleted == len(accepted_todo):
    print("Reconciliation successful: The sum of completed and incompleted todos matches the total number of todos.")   
else:
    print("!!! Warning !!! : Reconciliation failed: The sum of completed and incompleted todos does not match the total number of todos.")

# Reconciliation: the per user count of todos should match the total number of todos.
if sum(todos_per_user.values()) == len(accepted_todo):
    print("Reconciliation successful: The sum of todos per user matches the total number of todos.")   
else:
    print("!!! Warning !!! : Reconciliation failed: The sum of todos per user does not match the total number of todos.")   


# Final Reconcile
if len(todos_list) == len(accepted_todo) + len(rejected_todo):
    print("Final check is successful: every row is accounted for .")
else:
    print("!!! Warning !!! : Final check failed: the total number of todos does not match the sum of accepted and rejected todos.")


# SUMMARY
print(f"--- SUMMARY ---\nCompleted todos: {completed}\nIncompleted todos: {incompleted}\nTodos per user: {todos_per_user}")


# save the todos list to a JSON file
summary = {
    "completed_todos": completed,
    "incompleted_todos": incompleted,
    "todos_per_user": todos_per_user
}
with open("todo_summary.json", "w") as f:
    json.dump(summary, f, indent=2)


with open("rejected_todos.csv", "w" , newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "reason"])
    writer.writeheader()
    writer.writerows(rejected_todo)
