from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.models import Todo, TodoCreate, TodoUpdate, Priority

router = APIRouter()

# In-memory store
_todos: list[Todo] = []
_next_id: int = 1


def _find(todo_id: int) -> Todo | None:
    for todo in _todos:
        if todo.id == todo_id:
            return todo
    return None


def ok(data: object, status: int = 200) -> JSONResponse:
    return JSONResponse({"success": True, "data": data}, status_code=status)


def err(message: str, status: int) -> JSONResponse:
    return JSONResponse({"success": False, "error": message}, status_code=status)


@router.get("/todos")
def list_todos() -> JSONResponse:
    return ok([t.model_dump() for t in _todos])


@router.post("/todos")
def create_todo(payload: TodoCreate) -> JSONResponse:
    global _next_id
    todo = Todo(id=_next_id, title=payload.title, done=payload.done, priority=payload.priority)
    _todos.append(todo)
    _next_id += 1
    return ok(todo.model_dump(), status=201)


@router.get("/todos/filter/by-priority")
def filter_by_priority(priority: Priority) -> JSONResponse:
    matches = [t.model_dump() for t in _todos if t.priority == priority]
    return ok(matches)


@router.get("/todos/{todo_id}")
def get_todo(todo_id: int) -> JSONResponse:
    todo = _find(todo_id)
    if todo is None:
        return err("Todo not found", status=404)
    return ok(todo.model_dump())


@router.put("/todos/{todo_id}")
def update_todo(todo_id: int, payload: TodoUpdate) -> JSONResponse:
    for i, todo in enumerate(_todos):
        if todo.id == todo_id:
            updates = payload.model_dump(exclude_none=True)
            _todos[i] = todo.model_copy(update=updates)
            return ok(_todos[i].model_dump())
    return err("Todo not found", status=404)


@router.delete("/todos/{todo_id}")
def delete_todo(todo_id: int) -> JSONResponse:
    for i, todo in enumerate(_todos):
        if todo.id == todo_id:
            _todos.pop(i)
            return ok(None, status=200)
    return err("Todo not found", status=404)
