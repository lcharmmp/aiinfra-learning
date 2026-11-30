from .models import Experiment,Summary
from .utils.decorators import timed
from typing import Protocol
from collections.abc import Iterator

def return1():
    return 1
class ExperimentStore(Protocol):
    """store 需要提供的最小接口。"""

    def add(self, experiment: Experiment) -> Experiment: ...

    def list_all(self) -> list[Experiment]: ...

    def iter_all(self) -> Iterator[Experiment]: ...

    def find_by_id(self, experiment_id: str) -> Experiment: ...

    def delete(self, experiment_id: str) -> Experiment: ...
class ExperimentService:

    def __init__(self,store:ExperimentStore) -> None:
        self.store = store
    def printout1(self):
        return return1()
    def add(
            self,
            name,
            model,
            learning_rate,
            batch_size,
            accuracy,
            loss,
            notes="",
    ):
        experiment = Experiment(
            name=name,
            model=model,
            learning_rate=learning_rate,
            batch_size=batch_size,
            accuracy=accuracy,
            loss=loss,
            notes=notes,
        )

        return self.store.add(experiment)
    @timed
    def list_experiments(self):
        return self.store.list_all()
    def iter_experiments(self):
        return self.store.iter_all()
    def find_by_id(self,id):
        return self.store.find_by_id(id)

    def delete_by_id(self, id):
        return self.store.delete_by_id(id)

    def count(self):
        return self.store.count()
    @timed
    def summary(self) -> Summary:
        experiments = self.store.list_all()
        if not experiments:
            return Summary(
                count=0,
                best_accuracy= None,
                best_experiment=None,
                average_loss=None,
                models=()
            )

        best = max(experiments, key=lambda e: e.accuracy)

        average_loss = sum(e.loss for e in experiments) / len(experiments)
        models = tuple(set(e.model for e in experiments))
        return Summary(
            count=len(experiments),
            best_accuracy=best.accuracy,
            best_experiment=best.name,
            average_loss=average_loss,
            models=models,


        )