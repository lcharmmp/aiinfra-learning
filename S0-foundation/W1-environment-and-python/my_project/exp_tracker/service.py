from .models import Experiment
def return1():
    return 1
class ExperimentService:

    def __init__(self,store):
        self.store = store
    def printout1(self):
        return (return1())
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

    def list_experiments(self):
        return self.store.list_all()

    def find_by_id(self,id):
        return self.store.find_by_id(id)

    def delete_by_id(self, id):
        return self.store.delete_by_id(id)

    def count(self):
        return self.store.count()

    def summary(self):
        experiments = self.store.list_all()
        if not experiments:
            return {
                "count": 0
            }

        best = max(experiments, key=lambda e: e.accuracy)

        average_loss = sum(e.loss for e in experiments) / len(experiments)

        return {
            "count": len(experiments),
            "best_accuracy": best.accuracy,
            "best_experiment": best.experiment_id,
            "average_loss": average_loss,

        }