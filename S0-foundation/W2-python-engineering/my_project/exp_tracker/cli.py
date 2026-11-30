from pathlib import Path
from .service import ExperimentService
from .storage import JsonExperimentStore
from .errors import ExperimentTrackerError

DEFAULT_DATA_FILE = (
    Path(__file__).resolve().parent.parent / "data" / "experiments.json"
)
def build_parser():
    pass

def _prompt_text(label,allow_empty=False):
    while True:
        input_text = input(f"{label}: ").strip()
        if input_text or allow_empty:
            return input_text
        print("Please enter a valid input.")
#有改动
def _prompt_float(label,allow_empty=False):
    while True:
        input_text = input(f"{label}: ").strip()
        if input_text or allow_empty:
            try:
                return float(input_text)
            except ValueError:
                print("not valid")
        print("Please enter a valid input.")

def _prompt_int(label,allow_empty=False):
    while True:
        input_text = input(f"{label}: ").strip()
        if input_text or allow_empty:
            try:
                return int(input_text)
            except ValueError:
                print("not valid")

        print("Please enter a valid input.")

def _print_experiment(experiment):
    print(experiment.summary())

def _handle_add(service):
    print("\nAdding new experiment")
    name = _prompt_text("Experiment name")
    model = _prompt_text("Experiment model")
    learning_rate = _prompt_float("Experiment learning rate")
    batch_size = _prompt_int("Experiment batch size")
    accuracy = _prompt_float("Experiment accuracy")
    loss = _prompt_float("Experiment loss")
    notes = _prompt_text("Experiment notes/can be empty",allow_empty=True)
    #懒了
    experiment = service.add(name, model, learning_rate, batch_size, accuracy, loss, notes)
    print("Experiment added:")
    _print_experiment(experiment)

def _handle_list(service):
    # experiments = service.list_experiments()
    # if len(experiments) == 0:
    #     print("No experiments added\n")
    #     return
    # for experiment in experiments:
    #     _print_experiment(experiment)
    itergo = service.iter_experiments()
    while True:
        try:
            _print_experiment(next(itergo))
        except StopIteration:
            break

def _handle_find(service):
    id = _prompt_text("Experiment ID")
    print(_print_experiment(service.find_by_id(id)))

def _handle_delete(service):
    id = _prompt_text("Experiment ID")
    experiment = service.find_by_id(id)
    print("Experiment to be deleted:")
    _print_experiment(experiment)
    confirmation = _prompt_text("Are you sure you want to delete this experiment?y/n")
    if confirmation == "y":
        service.delete_by_id(id)
        print("Experiment deleted")
        return
    return
def _handle_print1(service):
    print(service.printout1())
def _handle_summary(service):
    print(service.summary())
MENU = """
================ 实验记录器 ================
1. 新增实验
2. 查看全部
3. 按 ID 查找
4. 按 ID 删除
5. 汇总统计
0. 退出
============================================
"""

def run_cli():
    store = JsonExperimentStore(DEFAULT_DATA_FILE)
    service = ExperimentService(store)
    #改成纯数字
    actions = {
        1: _handle_add,
        2: _handle_list,
        3: _handle_find,
        4: _handle_delete,
        5: _handle_summary,
        6: _handle_print1,
    }
    print(f'datafile: {DEFAULT_DATA_FILE}')
    while True:
        print(MENU)
        #这样的话ValueError会怎样？
        try:
            choice = _prompt_int("Select an action:")
        except (KeyboardInterrupt, EOFError):
            print("\nquit!")
            break
        if choice == 0:
            print("\nBye!")
            break
        action = actions.get(choice)
        if action is None:
            print("\nPlease enter a valid input.")
            continue
        try:
            action(service)
        except ExperimentTrackerError as e:
            print(f'操作失败: {e}')
        except(KeyboardInterrupt, EOFError):
            print("\n已取消")
        input(f'enter to continue')