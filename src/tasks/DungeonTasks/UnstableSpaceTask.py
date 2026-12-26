from src.tasks.DungeonTasks.DungeonTaskBase import Difficulty, DungeonTaskBase
from src.tasks.DungeonTasks.KanamiaTrialTask import KanamiaTrialRoute


TITLES = {
    'unstable_silent_city': '无音之都',
    'unstable_cursed_tomb': '诅咒的煌墓',
    'unstable_hunting_ground': '隐雾猎场',
    'unstable_decay': '衰败深处',
    'unstable_mirror': '镜中的审判',
    'unstable_factory': '机化处理所',
    'unstable_courtyard': '荒芜之庭',
    'unstable_reef': '环海石礁',
    'unstable_trial': '卡尼曼试炼',
}
FEATURE_REGIONS = {
    'unstable_entrance': (0.72, 0.40, 0.90, 0.66),
    'unstable_menu': (0.04, 0.02, 0.14, 0.08),
    'unstable_cancel': (0.86, 0.88, 0.95, 0.96),
    'confirm': (0.58, 0.69, 0.69, 0.79),
    'unstable_party_limit': (0.40, 0.235, 0.60, 0.31),
    'unstable_party_create': (0.85, 0.865, 0.96, 0.96),
    'unstable_party_submit': (0.44, 0.81, 0.56, 0.91),
    'unstable_party_leave': (0.89, 0.87, 0.95, 0.96),
    'unstable_party_confirm': (0.39, 0.43, 0.61, 0.52),
}


TARGET = 'Target Clear Count (0 for unlimited)'


class UnstableSpaceTask(KanamiaTrialRoute, DungeonTaskBase):
    task_name = 'Unstable Space'
    task_name_zh = '不稳定空间'
    task_desc = 'Start at the Unstable Space entrance. Unsupported dungeons are rerolled.'
    task_desc_zh = '在不稳定空间入口启动，仅进入已勾选的副本。'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_normal_difficulty = True
        self.default_config.update({'Difficulty': 'Normal', TARGET: 0})
        self.default_config.update(dict.fromkeys(self._supported_names(), True))
        self.config_type['Difficulty'] = {
            'type': 'drop_down',
            'options': ['Normal', 'Hard'],
        }

    @staticmethod
    def _supported_names():
        from src.tasks.DungeonTasks.dungeon_library import MASTER6_ROUTES
        return tuple(name for name in TITLES.values() if name in MASTER6_ROUTES)

    def _enabled_names(self):
        return {name for name in self._supported_names() if self.config.get(name, True)}

    def run(self):
        super().run()
        while self._enabled_names():
            self.difficulty = (Difficulty.HARD if self.config.get('Difficulty') in ('Hard', '困难')
                               else Difficulty.NORMAL)
            if not self.begin() or not self.route.run_route():
                self.return_to_initial_state()
                continue
            if self.record_successful_clear(self.config.get(TARGET, 0)):
                return
        self.log_error('请至少勾选一个不稳定空间副本')

    def _open_season_shop(self) -> bool:
        self.click(0.034, 0.557, after_sleep=1)
        if not self.wait_feature(
                'season_shop_selected', time_out=3,
                box=self.box_of_screen(0.012, 0.51, 0.056, 0.60)):
            self.log_error('未识别到赛季积分商店，已停止购买')
            return False
        return True

    def _visible(self, name, region, threshold=0.75):
        left, top, right, bottom = region
        return bool(self.find_feature(
            name, x=left, y=top, to_x=right, to_y=bottom,
            use_gray_scale=True, threshold=threshold, limit=1,
        ))

    def extra_scene_detector(self):
        # 两种背景下的退出副本文字，避开左侧副本名和右侧快捷键。
        return self._visible(
            ['unstable_exit_label', 'unstable_exit_dark'], (0.04, 0.19, 0.26, 0.26), 0.65,
        )

    def _wait_ui(self, feature, *, click=False, time_out=5):
        wait = self.wait_click_feature if click else self.wait_feature
        result = wait(
            feature, box=self.box_of_screen(*FEATURE_REGIONS[feature]),
            threshold=0.70 if feature == 'unstable_entrance' else 0.75,
            use_gray_scale=True, time_out=time_out, raise_if_not_found=False,
        )
        if not result:
            self.log_warning(f'等待界面特征超时：{feature}')
        return result

    def _menu_visible(self):
        return self._visible('unstable_menu', FEATURE_REGIONS['unstable_menu'])

    def _cancel_visible(self):
        return self._visible('unstable_cancel', FEATURE_REGIONS['unstable_cancel'])

    def _match_title(self):
        matches = self.find_feature(
            list(TITLES), x=0.37, y=0.044, to_x=0.55, to_y=0.122,
            threshold=0.65, use_gray_scale=True, limit=1,
        )
        matches.sort(key=lambda box: box.confidence, reverse=True)
        if not matches or matches[0].confidence < 0.75:
            return None
        if len(matches) > 1 and matches[0].confidence - matches[1].confidence < 0.1:
            return None
        return TITLES[matches[0].name]

    def _open_entrance(self):
        self.info_set('State', '等待不稳定空间入口')
        if not self._wait_ui('unstable_entrance', time_out=8):
            return False
        self.send_key('f', after_sleep=1)
        return True

    def _wait_for_dungeon_menu(self):
        return self._wait_ui('unstable_menu', time_out=10)

    def _reset_party(self):
        self.info_set('State', '匹配受阻，返回入口重置队伍')
        if not self._wait_for_dungeon_menu():
            return False
        self.send_key('esc')
        if not self._wait_ui('unstable_entrance', time_out=8):
            return False
        self.send_key('i')
        action = self.wait_feature(
            ['unstable_party_leave', 'unstable_party_create'],
            box=self.box_of_screen(0.85, 0.865, 0.96, 0.96),
            use_gray_scale=True, threshold=0.75, time_out=5, raise_if_not_found=False,
        )
        if not action:
            return False
        if action.name == 'unstable_party_create':
            self.info_set('State', '创建临时队伍')
            if not self._wait_ui('unstable_party_create', click=True):
                return False
            if not self._wait_ui('unstable_party_submit', click=True):
                return False

        self.info_set('State', '退出当前队伍')
        if not self._wait_ui('unstable_party_leave', click=True):
            return False
        if not self._wait_ui('unstable_party_confirm'):
            return False
        if not self._wait_ui('confirm', click=True):
            return False
        if not self._wait_ui('unstable_party_create'):
            return False
        self.send_key('esc')
        return self._wait_ui('unstable_entrance', time_out=8)

    def _match_result(self):
        if self._cancel_visible():
            return 'matching'
        if self._visible('unstable_party_limit', FEATURE_REGIONS['unstable_party_limit']):
            return 'limit'
        return None

    def _select_team(self):
        from src.tasks.DungeonTasks.dungeon_library import prepare_master6

        self.route = None
        while self._enabled_names():
            self.info_set('State', '等待不稳定空间匹配')
            if not self._wait_for_dungeon_menu():
                return False
            self.click(0.933, 0.920)
            result = self.wait_until(self._match_result, time_out=5)
            if result != 'matching':
                # 提示可能一闪而过。只在仍停留于选本页时操作队伍。
                if not self._menu_visible():
                    return False
                if not self._reset_party() or not self._configure_entry(self.difficulty):
                    return False
                continue
            name = self.wait_until(self._match_title, time_out=3)
            route = prepare_master6(self, name) if name in self._enabled_names() else None
            if route is not None and not self._reject_frost_mage():
                route.extra_scene_detector = self.extra_scene_detector
                self.route = route
                self.info_set('State', f'准备进入{name}')
                return True

            self.info_set('State', f'取消匹配：{name or "未识别副本"}')
            if not self._wait_ui('unstable_cancel', click=True):
                return False
        return False
