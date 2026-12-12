from src.ok_script_runtime import configure_ok_script_runtime, configure_pyappify_runtime

configure_ok_script_runtime()

import ok
from src.config import config
from src.gui.GroupedTasksPage import install_grouped_task_filter

if __name__ == '__main__':
    install_grouped_task_filter()
    config = config
    config['debug'] = True
    ok = ok.OK(config)
    configure_pyappify_runtime()
    ok.start()
