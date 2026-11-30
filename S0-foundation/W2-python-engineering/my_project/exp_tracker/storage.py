from __future__ import annotations
from pathlib import Path
import json
import logging
from .errors import StorageError,ValidationError,ExperimentNotFoundError
from .models import Experiment
from .utils.context import atomic_write

logger = logging.getLogger(__name__)

class JsonExperimentStore:
    def __init__(self,data_file):
        self.data_file = Path(data_file)
        self._ensure_storage()

    def _ensure_storage(self):
        #建所有父目录
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_file.exists():
            #[]空的experiments
            self._write_all([])

    def _write_all(self,experiments:list[Experiment]) -> None:
        payload = [experiment.to_dict() for experiment in experiments]
        # tmp_file = self.data_file.with_name(self.data_file.name+".tmp")
        #
        # try:
        #     tmp_file.write_text(
        #         json.dumps(payload, indent=2,ensure_ascii=False),
        #         encoding="utf-8",
        #     )
        #     tmp_file.replace(self.data_file)
        # except OSError as e:
        #     raise StorageError(f'导入数据失败') from e
        try:
            with atomic_write(self.data_file) as file:
                json.dump(payload, file,ensure_ascii=False,indent=2)
        except OSError as e:
            raise StorageError(f'导入数据失败：{self.data_file}') from e

        logger.debug("wrote %d experiments to %s",len(payload),self.data_file)
    def _read_all(self):
        #此函数返回列表experiments
        try:
            text = self.data_file.read_text(encoding="utf-8")
        except OSError as e:
            raise StorageError(f'读取失败') from e

        try:
            raw_json = json.loads(text)
        except json.JSONDecodeError as e:
            raise StorageError(f'json不合法') from e

        if not isinstance(raw_json, list):
            raise StorageError(f'顶层需是列表')

        experiments = []
        for index,item in enumerate(raw_json):
            if not isinstance(item, dict):
                raise StorageError(f'第{index}条不是json')

            try:
                experiments.append(Experiment.from_dict(item))
            except ValidationError as e:
                raise StorageError(f'第{index}条数据val失败：{e}') from e

        return experiments

    def add(self,experiment):
        if not isinstance(experiment, Experiment):
            raise TypeError(f'add accpets only Experiment')
        experiments = self._read_all()

        if any(item.experiment_id == experiment.experiment_id for item in experiments):
            raise StorageError(f'id 已存在')

        experiments.append(experiment)
        self._write_all(experiments)
        return experiment

    def delete_by_id(self,experiment_id):
        #也许不用判断是否是数字？
        experiments = self._read_all()
        #变了，对照下，那样写是否有原因
        for index, experiment in enumerate(experiments):
            if experiment.experiment_id == experiment_id:
                experiments.remove(experiment)
                self._write_all(experiments)
                return experiment
        raise ExperimentNotFoundError(f'没找到呀')

    def list_all(self):
        logger.debug("list all experiments")
        return self._read_all()

    def find_by_id(self,experiment_id):
        experiments = self._read_all()
        for experiment in experiments:
            if experiment.experiment_id == experiment_id:
                return experiment
        raise ExperimentNotFoundError(f'没找到呀')

    def iter_all(self):
        logger.debug("iter all experiments")
        for experiment in self._read_all():
            yield experiment

    def count(self):
        return len(self._read_all())