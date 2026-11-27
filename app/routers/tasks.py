from typing import Annotated

from fastapi import (
    APIRouter,
    Response,
    Request,
    status,
    HTTPException,
    Path
)
from fastapi.responses import (
    HTMLResponse,
    PlainTextResponse,
    RedirectResponse
)
from fastapi.templating import Jinja2Templates


TaskData = dict[str, str | int | bool]

router = APIRouter(prefix="/tasks", tags=["tasks"])
templates = Jinja2Templates(directory="templates")

tasks: list[TaskData] = [
    {"id": 1, "title": "Изучить FastAPI", "completed": False},
    {"id": 2, "title": "Сверстать страницу", "completed": True},
    {"id": 3, "title": "Организовать макет", "completed": True},
    {"id": 4, "title": "Довести до рабочего состояние", "completed": True},
]


@router.get("", response_class=HTMLResponse, name="task_list")
async def list_tasks(request: Request,
                    q: str | None =None,
                    status: str | None = None,
                    sort: str = ''
                    ) -> Response:
    query = (q or '').strip()
    filtered_tasks = [
        task for task in tasks if query.casefold() in str(task["title"]).casefold()
        and(status != "active" or not task["completed"])
        and(status != "completed" or task["completed"])
    ]
    if sort:
        filtered_tasks.sort(key=lambda task: task["title"])
    context = {"tasks": filtered_tasks, "q": query}
    return templates.TemplateResponse(request, "tasks/index.html", context)


@router.get("/tag/{name}", response_class=HTMLResponse)
async def get_task_by_tag(name: Annotated[str, Path(min_length=2)]):
    normalized_name = name.casefold()
    filtered_tasks = [
        task for task in tasks if normalized_name in str(task["title"]).casefold()
    ]
    if filtered_tasks:
        response = "".join(f"<li>{task["title"]}</li>" for task in filtered_tasks)
        return f"<ul>{response}</ul>"
    return HTTPException(status_code=404, detail="Tasks not found")



@router.get("/health")
async def health(request: Request) -> Response:
    return Response(
        content="ok",
        status_code=200,
        media_type="text/plain"
    )

@router.get(
    "/info",
    response_class=HTMLResponse,
    status_code=status.HTTP_200_OK,
)
async def task_info(response: Response) -> str:
    response.headers["X-Tasks_Count"] = str(len(tasks))
    return f"<p>Всего задач: {len(tasks)}</p>"


@router.get("/first-title", response_class=PlainTextResponse)
async def first_task_title(response: Response) -> str:
    if not tasks:
        response.status_code = status.HTTP_404_NOT_FOUND
        return "Задач пока нет"
    return str(tasks[0]["title"])


@router.get("/all")
async def redirect_to_tasks() -> RedirectResponse:
    return RedirectResponse(url="/tasks", status_code=307)


@router.get("/count", response_class=PlainTextResponse)
async def tasks_count(q: str | None = None) -> Response:
    filtered_tasks = tasks
    if q is not None:
        normalized_query = q.casefold()
        filtered_tasks = [
            task for task in tasks if normalized_query in str(task["title"].casefold())
        ]
    if not filtered_tasks:
        return Response(status_code=204)
    return Response(
        content=f"Всего {len(filtered_tasks)} задач",
        status_code=status.HTTP_200_OK,
        media_type="text/plain",
    )


@router.get("/first", response_class=HTMLResponse, name="get_first_task")
async def get_first_task(request: Request):
    return RedirectResponse(request.url_for("show_first", task_id=1), status_code=307)


@router.get("/{task_id}", response_class=HTMLResponse, name="show_first")
async def show_task(
    request: Request,
    task_id: Annotated[int, Path(gt=0)]
    ) -> Response:
    task = next((task for task in tasks if task["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return templates.TemplateResponse(
        request=request,
        name="tasks/show.html",
        context={"task": task}
    )
