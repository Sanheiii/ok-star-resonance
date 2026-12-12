# 快速开始

## 下载

China 与 Global 版本的区别仅在于检查更新所使用的服务器，与目标游戏版本无关。

- [GitHub Releases](https://github.com/Sanheiii/ok-star-resonance/releases)
- [夸克网盘](https://pan.quark.cn/s/53ef87577da9?pwd=nVL9)

<div class="doc-alert doc-alert-danger">
  <strong>请从可信渠道下载</strong>
  <p>本项目不授权任何人售卖软件。第三方重新打包的程序可能包含恶意代码。</p>
</div>

## 安装与启动

1. 从上述渠道下载最新版本并解压或安装。
2. 如果杀毒软件拦截程序，将下载目录和安装目录加入信任区。
3. 默认模式下，在当前桌面启动《星痕共鸣》，使用 16:9 分辨率，最低 1280×720。需要继续使用主桌面的键鼠时，按下方的子会话步骤启动。
4. 启动 ok-star-resonance，并在设置中选择正确的客户端语言。
5. 保持游戏窗口位于前台，然后选择需要运行的任务。

## ChildSession

子会话使用独立的 Windows 桌面，分辨率为 1920×1080。游戏、截图和模拟输入都在子会话内运行。已在主桌面启动的游戏不会自动移入子会话。

1. 启动 ok-star-resonance，打开「子会话」（Child Session）页。如果 Windows 尚未启用子会话，以管理员身份启动本程序，在该页的「设置」中启用一次。
2. 在设备的截图方式中选择 `ChildSession`，输入方式会自动切换。回到子会话页，点击「启动」。
3. 在子会话中启动游戏。需要手动操作时，关闭「仅查看」。确认页面显示游戏窗口和分辨率后再运行任务。
4. 返回普通模式时，先停止任务并保存游戏进度，再停止子会话，将截图方式切回 `WGC` 或 `BitBlt_RenderFull`。

停止子会话会关闭其中的游戏。退出本程序时，由本程序启动的子会话也会注销。选用 `ChildSession` 后，默认会随程序启动子会话，可在子会话设置中关闭自动启动。

## 可选内容

需要修改内置识别模板时，可以将模板仓库克隆到项目根目录的 `ok_templates`：

```powershell
git clone https://github.com/Sanheiii/ok-star-resonance-templates.git ok_templates
```

`ok_templates` 和 `midi` 都属于可选的本地内容，默认不会提交到 Git。

## 使用前检查

- 关闭显卡滤镜、锐化与游戏画面上的 FPS 叠加层。
- 游戏内使用自定义按键时，在应用设置中同步配置受支持的按键。
- 依赖抓包位置数据的任务需要选择正确的网卡，或改用 WinDivert。
- 游戏窗口需要在其所在的桌面保持前台，请勿遮挡或最小化。
