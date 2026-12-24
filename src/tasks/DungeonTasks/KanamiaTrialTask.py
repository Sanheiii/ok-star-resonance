from math import dist


class KanamiaTrialRoute:
    INSTRUMENT_POSITION = (127.950, 188.320)
    ARENA = (127.337, 129.118)
    FIRST_ENTITY = 3473728
    MONSTER = 1
    NPC = 2

    def run_route(self):
        if self.investigate(self.INSTRUMENT_POSITION, interaction_delay=1) is False:
            return False
        self.info_set('State', '前往卡尼曼试炼战斗区域')
        route = ((127.548, 186.092), (126.823, 150.646), self.ARENA)
        if self.move_to_positions(route, node_tolerance=1, enable_sprint=True) is not None:
            self.log_error('前往试炼战斗区域失败')
            return False
        if not self._fight('第一轮'):
            return False
        if not self._interact('试炼实体', uuid=self.FIRST_ENTITY):
            return False
        if not self._fight('第二轮'):
            return False
        if not self._interact('怪物 40324', entity_type=self.MONSTER, attr_id=40324,
                              scroll=True, move_delay=4):
            return False
        if not self._fight('第三轮'):
            return False
        if not self._interact('NPC', entity_type=self.NPC, move_delay=10):
            return False
        self.info_set('State', '跳过Boss出场动画')
        for _ in range(3):
            self.send_key('esc', after_sleep=2)
            self.next_frame()
            if self._in_dungeon():
                break

        boss = self._wait_target('首领', entity_type=self.MONSTER)
        if boss is None or not self._approach(boss[1]):
            return False
        self.sleep(1)
        self.click(0.5, 0.5, key='left')
        return self._fight('首领') and self.handle_end()

    def _approach(self, position):
        if self.move_to_position(self.position, position, target_tolerance=1, enable_sprint=True):
            return True
        self.log_error(f'移动失败：{position}')
        return False

    def _wait_target(self, label, *, uuid=None, entity_type=None, attr_id=None):
        self.info_set('State', f'等待{label}出现')

        def find_target():
            self._require_packet_capture()
            origin = self.position
            if origin is None:
                return None
            candidates = (
                (key, entity['position'])
                for key, entity in self.nearby_entities.items()
                if (uuid is None or key == uuid)
                and (entity_type is None or entity.get('entity_type') == entity_type)
                and (attr_id is None or entity.get('attr_id') == attr_id)
                and entity.get('position') is not None
                and not entity.get('is_dead')
            )
            return min(candidates, key=lambda item: dist(self._xz(origin), self._xz(item[1])), default=None)

        target = self.wait_until(find_target, time_out=60)
        if not target:
            self.log_error(f'等待{label}超时')
            return None
        return target

    def _interact(self, label, *, scroll=False, move_delay=0, **filters):
        target = self._wait_target(label, **filters)
        if target is None:
            return False
        uuid, position = target
        if move_delay:
            self.sleep(move_delay)
        for attempt in (1, 2):
            entity = self.nearby_entities.get(uuid)
            if entity is None:
                return True
            position = entity.get('position') or position
            self.info_set('State', f'前往{label}交互（第{attempt}次）')
            if not self._approach(position):
                return False
            self.sleep(1)
            if uuid not in self.nearby_entities:
                return True
            if scroll:
                self.scroll(self.width_of_screen(0.5), self.height_of_screen(0.5), -1)
                self.sleep(0.2)
            self.send_key('f')
            if self.wait_until(lambda: uuid not in self.nearby_entities, time_out=3):
                return True
        self.log_error(f'{label}交互后仍未消失')
        return False

    def _fight(self, label):
        self.info_set('State', f'{label}战斗中')
        key = self.get_custom_key('Auto Battle')
        if self.is_auto_combat_enabled() is not True:
            self.send_key(key)
        try:
            if not self.wait_in_combat():
                self.log_error(f'{label}未进入战斗')
                return False
            if not self.wait_out_of_combat():
                self.log_error(f'{label}战斗超时')
                return False
            return True
        finally:
            if self.is_auto_combat_enabled() is not False:
                self.send_key(key)
