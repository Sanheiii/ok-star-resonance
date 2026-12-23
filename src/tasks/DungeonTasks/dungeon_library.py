from copy import copy

from src.tasks.DungeonTasks.BarrenCourtyardTask import BarrenCourtyardTask
from src.tasks.DungeonTasks.KanamiaTrialTask import KanamiaTrialRoute
from src.tasks.DungeonTasks.DungeonTaskBase import Difficulty
from src.tasks.DungeonTasks.MirrorJudgmentTask import MirrorJudgmentTask


MASTER6_ROUTES = {
    '卡尼曼试炼': KanamiaTrialRoute,
    '镜中的审判': MirrorJudgmentTask,
    '荒芜之庭': BarrenCourtyardTask,
}


def prepare_master6(task, name):
    route_type = MASTER6_ROUTES.get(name)
    if route_type is None:
        return None
    original = task if isinstance(task, route_type) else task.get_task_by_class(route_type)
    if original is None:
        return None
    # 复用框架已初始化的执行器，隔离原任务的难度和本轮路线状态。
    route = copy(original)
    route.info = task.info
    route.difficulty = Difficulty.MASTER6
    return route
