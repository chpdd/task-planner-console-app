import datetime as dt
from pathlib import Path

from task_planner import settings, Planner

import utils

if __name__ == "__main__":
    tasks_file_name = Path(__file__).parent / "datafiles" / "tasks8.txt"
    days_file_name = Path(__file__).parent / "datafiles" / "days8.txt"

    # default_task_work_hours = 2
    # default_day_work_hours = 4
    settings.dflt_day_work_hours = 4
    settings.dflt_task_work_hours = 2
    start_date = dt.date(day=1, month=1, year=2025)
    # start_date = dt.date.today()
    tasks = utils.read_tasks_from_file(tasks_file_name)
    manual_days = utils.read_days_from_file(days_file_name)
    planner = Planner(tasks=tasks, manual_days=manual_days, start_date=start_date)

    print(utils.tasks_str_table_rus(planner.tasks, "Таблица задач"))
    allocation_types = [
        (Planner.importance_allocation, "Распределение по важности"),
        (Planner.interest_allocation, "Распределение по интересу"),
        (Planner.interest_importance_allocation, "Распределение по важности умноженной на интерес"),
        (Planner.points_allocation, "Распределение по важности, умноженной на часы"),
        (Planner.force_procrastination_allocation, 'Распределение "принудительная прокрастинация"'),
    ]
    print("Виды распределений:")
    for i in range(len(allocation_types)):
        print(f"{i + 1}. {allocation_types[i][1]}")
    print("Напишите номер распределения, которое хотите применить: ", end="")
    k = input()
    while not k.isdigit() or not (0 < int(k) <= len(allocation_types)):
        print(f"Введённое значение должно быть числом от 1 до {len(allocation_types)}")
        k = input()
    k = int(k) - 1
    allocation_types[k][0](planner)

    result_file_name = "planner_result.txt"
    print()
    print(utils.failed_tasks_str_table_rus(planner.failed_tasks))
    print(utils.calendar_str_tables_rus(planner.calendar), end="")
    utils.write_result_to_file(planner.tasks, planner.failed_tasks, planner.calendar, file_name=result_file_name,
                               allocation_type=allocation_types[k][1])
