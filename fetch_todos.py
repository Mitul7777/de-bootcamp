import json 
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


title = fetch_todo_title(5)  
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
    raise SystemExit(1)
# else:
#     print(f"Fetching todos list : {len(todos_list)} todos found.")


# Count completed vs not completed
count_completed_todos = []
count_incompleted_todos = []
for todo in todos_list:
    if todo['completed'] == True:
        count_completed_todos.append(todo)
    else:
        count_incompleted_todos.append(todo)
completed = len(count_completed_todos)
incompleted = len(count_incompleted_todos)


# Count how many todos each userId has.
todos_per_user = {}
for todo in todos_list:
    user_id = todo['userId']
    todos_per_user[user_id] = todos_per_user.get(user_id, 0) + 1

# Recocilation: Check if the sum of completed and incompleted todos equals the total number of todos.
if completed + incompleted == len(todos_list):
    print("Reconciliation successful: The sum of completed and incompleted todos matches the total number of todos.")   
else:
    print("!!! Warning !!! : Reconciliation failed: The sum of completed and incompleted todos does not match the total number of todos.")

# Reconciliation: the per user count of todos should match the total number of todos.
if sum(todos_per_user.values()) == len(todos_list):
    print("Reconciliation successful: The sum of todos per user matches the total number of todos.")   
else:
    print("!!! Warning !!! : Reconciliation failed: The sum of todos per user does not match the total number of todos.")   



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
