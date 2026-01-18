import datetime as dt
from tabulate import tabulate

from task_planner import settings, Task, Day


def str_to_bool(string):
    return True if string == "True" else False


def str_to_date(string):
    return dt.datetime.strptime(string, "%d.%m.%Y").date()


def read_class_instances(class_init, file_name: str, pos_args_names: []) -> []:
    result = []
    for args, kwargs in read_args_kwargs(file_name, pos_args_names):
        result.append(class_init(*args, **kwargs))
    return result


def read_args_kwargs(file_name, pos_args_names: []) -> []:
    result = []
    names_int_args = ("interest", "work_hours", "importance", "id")
    names_date_args = ("deadline")
    with open(file_name, 'r', encoding="UTF-8") as input_file:
        lines = input_file.readlines()
    for line in lines:
        if line.count(",") == 0 and "=" not in line:
            continue
        args_list = line.strip().split(",")
        kwargs = dict()
        args = []
        for i in range(len(args_list)):
            arg_str = args_list[i].strip()
            if i < len(pos_args_names):
                if pos_args_names[i] == "date":
                    arg_str = str_to_date(arg_str)
                args.append(arg_str)
            else:
                for symb in "=:":
                    if symb in arg_str:
                        keyword, arg = arg_str.split(symb)
                        arg = arg.strip()
                        keyword = keyword.strip()
                        if keyword in names_date_args:
                            arg = str_to_date(arg)
                        elif keyword in names_int_args:
                            arg = int(arg)
                        kwargs[keyword] = arg
        result.append((args, kwargs))
    return result


def print_instances(input_list: [], *attrs):
    for instance_ in input_list:
        print(to_str_instance(instance_, *attrs))


def to_str_instance(instance, *attrs):
    return ", ".join([f"{attr}={getattr(instance, attr, 'None')}" for attr in attrs])


def get_hours_from_timedelta(td_obj: dt.timedelta) -> int:
    return td_obj.total_seconds() // 3600


def get_instance_by_attr(instance_list, attr_name, attr_value):
    for instance_ in instance_list:
        if getattr(instance_, attr_name) == attr_value:
            return instance_
    return None


def date_to_normal_str(arg_date: dt.date | None):
    if not isinstance(arg_date, dt.date):
        return arg_date
    return arg_date.strftime("%d.%m.%Y")


def str_present_rus(task: Task) -> str:
    present_str = f"{task.id}. {task.name},"
    if task.deadline:
        present_str += f" дедлайн {date_to_normal_str(task.deadline)}"
    present_str += (f" интерес: {task.interest}/10, время выполнения в часах: {task.work_hours},"
                    f" важность: {task.importance}")
    return present_str


def read_tasks_from_file(tasks_file_name: str) -> list[Task]:
    task_args_names = ["name"]
    tasks: list[Task] = []
    for args, kwargs in read_args_kwargs(tasks_file_name, task_args_names):
        for name, val in zip(task_args_names, args):
            kwargs[name] = val

        if "work_hours" not in kwargs:
            kwargs["work_hours"] = settings.dflt_task_work_hours
        tasks.append(Task(**kwargs))
    return tasks


def read_days_from_file(days_file_name: str) -> list[Day]:
    day_args_names = ["date"]
    manual_days: list[Day] = []
    for args, kwargs in read_args_kwargs(days_file_name, day_args_names):
        for name, val in zip(day_args_names, args):
            kwargs[name] = val
        if "work_hours" not in kwargs:
            kwargs["work_hours"] = settings.dflt_day_work_hours
        manual_days.append(Day(**kwargs))
    return manual_days


def write_result_to_file(tasks: list[Task], failed_tasks: list[Task], calendar: list[Day], file_name: str,
                         allocation_type: str) -> None:
    result = "\n".join([tasks_str_table_rus(tasks, "Таблица задач"),
                        f"Тип распределения: {allocation_type}",
                        failed_tasks_str_table_rus(failed_tasks),
                        calendar_str_tables_rus(calendar)])

    with open(file_name, "w", encoding="utf-8") as f:
        f.write(result)


def tasks_str_table_rus(tasks: list[Task] | None = None, title: str = "Таблица задач") -> str:
    result = ""
    if len(tasks):
        result += f"{title}\n"
        headers = ["id", "Название", "Дедлайн", "Интерес(от 1 до 10)", "Важность(от 1 до 10)",
                   "Время выполнения(в часах)"]
        tasks_lists = []
        for task in tasks:
            task_list = [task.id, task.name, date_to_normal_str(task.deadline), task.interest, task.importance,
                         task.work_hours]
            tasks_lists.append(task_list)
        result += tabulate(tasks_lists, headers=headers, tablefmt="pretty") + "\n"
    return result


def failed_tasks_str_table_rus(failed_tasks) -> str:
    return tasks_str_table_rus(tasks=sorted(list(failed_tasks), key=lambda task: task.id),
                               title="Невыполненные задачи")


def tasks_str_rus(tasks: list[Task] | None = None, title: str = "Задачи:") -> str:
    result = ""
    if len(tasks):
        result += f"{title}\n"
        for task in tasks:
            result += str_present_rus(task) + "\n"
        result += "\n"
    return result


def failed_tasks_str_rus(failed_tasks) -> str:
    return tasks_str_rus(tasks=sorted(list(failed_tasks), key=lambda task: task.id),
                         title="Невыполненные задачи")


def calendar_str_rus(calendar, title: str = "Календарь с распределёнными задачами") -> str:
    result = f"{title}\n"
    for day in calendar:
        if day.has_tasks():
            result += f"{(date_to_normal_str(day.date))} есть {day.work_hours} рабочий/их час/ов:\n"
            for task, work_hours in day.schedule.items():
                result += f'Делать задачу "{task.name}" на протяжении {work_hours} часов/а\n'
            result += "\n"
    return result


def calendar_str_tables_rus(calendar, title: str = "Календарь с распределёнными задачами") -> str:
    result = f"{title}\n"
    headers = ["id", "Название", "Дедлайн", "Интерес(от 1 до 10)", "Важность(от 1 до 10)",
               "Время выполнения задачи(в часах)", "Время работы над задачей(в часах)"]
    for day in calendar:
        if day.has_tasks():
            result += f"{(date_to_normal_str(day.date))} есть {day.work_hours} рабочий/их час/ов:\n"
            tasks_lists = []
            for task, work_hours in day.schedule.items():
                task_list = [task.id, task.name, date_to_normal_str(task.deadline), task.interest,
                             task.importance, task.work_hours, work_hours]
                tasks_lists.append(task_list)
            result += tabulate(tasks_lists, headers=headers, tablefmt="pretty") + "\n"
            result += "\n"
    return result
