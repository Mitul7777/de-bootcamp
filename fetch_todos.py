import json 
import csv
import requests
import logging

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s, %(levelname)s, %(message)s",
                    handlers=[logging.FileHandler("fetch_todos.log"),
                             logging.StreamHandler()]

)
def fetch_todo_title(todo_id):
    try:
        response = requests.get(f"https://jsonplaceholder.typicode.com/todos/{todo_id}", timeout=10)
        response.raise_for_status()  # Raise an exception for HTTP errors
        data = response.json()
        return data['title']
    except requests.exceptions.HTTPError as error:
        logging.error("Server said no: %s", error)
        return None
    except requests.exceptions.RequestException as error:
        logging.error("Could not reach the server: %s", error)
        return None


title = fetch_todo_title(4) 
if title is None:
    logging.error("No title found for the given todo_id.")
else:
    logging.info("Title: %s", title)

def fetch_todos_list():
    try:
        response = requests.get(f"https://jsonplaceholder.typicode.com/todos", timeout=10)
        response.raise_for_status()  # Raise an exception for HTTP errors
        data = response.json()
        logging.info("Number of todos fetched: %d", len(data))
        return data
    except requests.exceptions.HTTPError as error:
            logging.error("Failed to fetch todos list: %s", error)
            return None
    except requests.exceptions.RequestException as error:
            logging.error("Could not reach the server: %s", error)
            return None

todos_list = fetch_todos_list()  
if todos_list is None:
    logging.error("Could not fetch todos list.")
    raise SystemExit(1) # the script stops with SystemExit(1) instead of writing a file of zeros

# Test data. Adding just broken records
todos_list.append({"userId": 1, "id": 201, "title": "broken one"})
todos_list.append({"userId": 2, "id": 202, "title": "broken two", "completed": "yes"})
todos_list.append({"userId": "abc", "id": 203, "title": "broken three", "completed": False})

def validate_todo(todo):
    # checck 1: Check every needed key must be present: 'userId', 'id', 'title', and 'completed'.
    for key in ['userId', 'id', 'title', 'completed']:
        if key not in todo:
            return f"Missing key '{key}' "
    # check 2: Check the data types of each key.
    if not isinstance(todo['userId'], int):
        return f"Invalid data type for 'userId' "
    if not isinstance(todo['id'], int):
        return f"Invalid data type for 'id' "
    if not isinstance(todo['title'], str):
        return f"Invalid data type for 'title' "
    if not isinstance(todo['completed'], bool):
        return f"Invalid data type for 'completed' "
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

logging.info("Received: %d, Accepted: %d, Rejected: %d", len(todos_list), len(accepted_todo), len(rejected_todo))

for item in rejected_todo:
    logging.warning("Rejected todo: %s Reason: %s", item["id"],item["reason"])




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
    logging.info("Check Ok: completed + incompleted matches with accepted todo .")
else:
    logging.error("Check Failed: completed + incompleted  does not match accepted todo .")
    raise SystemExit(1) # the script stops with SystemExit(1) instead of writing a file of zeros

# Reconciliation: the per user count of todos should match the total number of todos.
if sum(todos_per_user.values()) == len(accepted_todo) :
    logging.info("Check Ok: The sum of todos per user matches the total number of todos.")
else:
    logging.error("Check Failed: The sum of todos per user does not match the total number of todos.")
    raise SystemExit(1)

# Final Reconcile
if len(todos_list) == len(accepted_todo) + len(rejected_todo) :
    logging.info("Final check is Ok: every row is accounted for .")
else:
    logging.error("Final check failed: the total number of todos does not match with accepted todo + rejected todos.")
    raise SystemExit(1)


# SUMMARY
logging.info("--- SUMMARY ---")
logging.info("Completed todos: %d", completed)
logging.info("Incompleted todos: %d", incompleted)
logging.info("Todos per user: %s", todos_per_user)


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


logging.info("Summary saved to todo_summary.json ")
logging.info("Rejected todos saved to rejected_todos.csv")

