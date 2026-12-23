import os

from ok import ConfigOption

from src.dungeon_config import DUNGEON_SETTINGS
from src.interaction.PynputInteraction import PynputInteraction
from src.interaction.HybridInteraction import HybridInteraction
from src.key_config import KEY_SETTINGS
from src.pushdeer_config import PUSHDEER_SETTINGS


version = "dev"

key_config_option = ConfigOption(
    name = "Game Settings",
    default = {
        "Game Language": "简体中文"
    },
    config_type={
        "Game Language": {
            "type": "drop_down",
            "options": ["简体中文", "繁體中文", "English", "日本語"],
        }
    },
)


config = {
    'custom_tasks':True, # enable creating and editing custom tasks
    'debug': False,  # Optional, default: False
    'gui': {'type': 'qt'},
    'child_session': {'resolution': (1920, 1080)},
    'config_folder': 'configs',
    'global_configs': [
        key_config_option,
        KEY_SETTINGS,
        DUNGEON_SETTINGS,
        PUSHDEER_SETTINGS,
    ],
    'gui_icon': 'icons/icon.png',
    'wait_until_before_delay': 0,
    'wait_until_check_delay': 0,
    'wait_until_settle_time': 0,
    'ocr': {
        'lib': 'onnxocr',
        'params': {
            'use_openvino': True,
        }
    },
    'windows': {  # required  when supporting windows game
        'exe': ['Star.exe', 'BPSR.exe', 'BPSR_STEAM.exe', 'StarTW.exe', 'StarASIA.exe', 'StarSEA.exe', 'StarSEA_STEAM.exe', 'StarASIA_STEAM.exe'],
        # 'hwnd_class': 'UnrealWindow', #增加重名检查准确度
        'interaction': [PynputInteraction, HybridInteraction],
        'capture_method': ['WGC', 'BitBlt_RenderFull'],  # Windows版本支持的话, 优先使用WGC, 否则使用BitBlt_Full
        'check_hdr': True, #当用户开启AutoHDR时候提示用户, 但不禁止使用
        'force_no_hdr': False, #True=当用户开启AutoHDR时候禁止使用
        'require_bg': True # 要求使用后台截图
    },
    'start_timeout': 120,  # default 60
    'window_size': { #ok-script窗口大小
        'width': 1200,
        'height': 800,
        'min_width': 600,
        'min_height': 450,
    },
    'supported_resolution': {
        'ratio': '16:9', #支持的游戏分辨率
        'min_size': (1280, 720), #支持的最低游戏分辨率
        'resize_to': [(2560, 1440), (1920, 1080), (1600, 900), (1280, 720)], #如果非16:9自动缩放为 resize_to
    },
    'analytics': {
        # 'report_url': 'http://report.ok-script.cn:8080/report', #上报日活, 可选
    },
    'links': {
            'default': {
                'github': 'https://github.com/sanheiii/ok-star-resonance',
            }
        },
    'screenshots_folder': "screenshots", #截图存放目录, 每次重新启动会清空目录
    'gui_title': 'ok-star-resonance',  # Optional
    'template_matching': {
        'template_folder': os.path.join('assets', 'templates'),
        'default_horizontal_variance': 0.002, #默认x偏移, 查找不传box的时候, 会根据coco坐标, match偏移box内的
        'default_vertical_variance': 0.002, #默认y偏移
        'default_threshold': 0.8, #默认threshold
    },
    'version': version, #版本
    'update_pyappify': {
        'to_version': '1.1.7',
        'zip_url': 'https://github.com/Sanheiii/ok-star-resonance/releases/download/v1.3.2/ok-star-resonance-win32.zip',
        'sha256': '7e6239c6807db11d705ee154ff96e0541d4a3681f26f1a14fe9d909071713ed6',
    },
    'my_app': ['src.globals', 'Globals'], # 全局单例对象, 可以存放加载的模型, 使用og.my_app调用
    'custom_tabs': [
        ["src.gui.PacketCaptureTab", "PacketCaptureTab"],
        ["src.gui.EnvironmentTab", "EnvironmentTab"],
    ],
    'onetime_tasks': [  # tasks to execute
        ["ok", "DiagnosisTask"],
        ["src.tasks.GuildHuntAssistTask", "GuildHuntAssistTask"],
        ["src.tasks.MidiPlayerTask", "MidiPlayerTask"],
        ["src.tasks.MahjongTask", "MahjongTask"],
        ["src.tasks.TutorialTask", "TutorialTask"],
        ["src.tasks.DungeonTasks.UnstableSpaceTask", "UnstableSpaceTask"],
        ["src.tasks.DungeonTasks.MirrorJudgmentTask", "MirrorJudgmentTask"],
        ["src.tasks.DungeonTasks.IllusionShroudDragonClawValleyTask", "IllusionShroudDragonClawValleyTask"],
        ["src.tasks.DungeonTasks.BarrenCourtyardTask", "BarrenCourtyardTask"],
        ["src.tasks.DungeonTasks.IllusionShroudMoonveilWildsTask", "IllusionShroudMoonveilWildsTask"],
        ["src.tasks.DungeonTasks.IllusionShroudDarkMistFortressTask", "IllusionShroudDarkMistFortressTask"],
        ["src.tasks.DungeonTasks.CavernZeroTask", "CavernZeroTask"],
    ],
    'trigger_tasks':[
        ["src.tasks.FishingTask", "FishingTask"],
        ["src.tasks.ClaimMonthlyPassTask", "ClaimMonthlyPassTask"],
        ["src.tasks.GatherTask", "GatherTask"],
        ["src.tasks.AimPurchaseButtonTask", "AimPurchaseButtonTask"],
        ["src.tasks.AutoSkillTask", "AutoSkillTask"],
        ["src.tasks.AutoPartyTask", "AutoPartyTask"],
        ["src.tasks.MissionEntryTask", "MissionEntryTask"],
        ["src.tasks.AutoReviveTask", "AutoReviveTask"],
        ["src.tasks.DissonanceS4CombatAssistTask", "DissonanceS4CombatAssistTask"],
    ]
}
