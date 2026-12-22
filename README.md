# 小海科技剪辑 · Xiaohai Tech Cut

把一份电脑录屏和一条中文录音交给 Codex，剪成保留本人原声、带字幕和重点放大的科技教程。适合软件演示、AI 工具实测和操作讲解。

**默认输出**　1920 × 1080 横屏 · 30 fps · MP4 成片 · 独立 SRT 字幕

## 第一次使用

安装完成后，在 Codex 中添加录屏和录音，或者给出两个本地文件的路径。复制下面这段话即可开始。

> 用 $xiaohai-tech-cut 剪这期视频。屏幕画面是 screen.mp4，原声是 voice.m4a。两份素材分开录制，请按讲解匹配操作，保留我的原声和自然停顿，删除说错后重录的句子。点击按钮时放大重点，给操作结果留出阅读时间。输出带中文字幕的 MP4 和独立 SRT。

如果边操作边讲解，告诉 Codex「两份素材是同时录的」。如果声音已在录屏里，只发一个文件并说明要保留哪条音轨。

## 安装

以下步骤适用于 Windows PowerShell。需要 Codex、Git 和 Python。首次配置需要联网下载依赖和语音模型。

本项目调用两个独立的 Skill，三个目录需要放在同一个 Codex 技能目录下。

| 目录 | 用途 |
| --- | --- |
| [ai-cut](https://github.com/doublegou/AI-Cut-Skills/tree/main/ai-cut) | 探测素材、转写人声、辅助同步、生成粗剪单和质检报告 |
| [f-remotion](https://github.com/flyl1u/fly-remotion/tree/main/skills/f-remotion) | 将字幕换算成帧时间轴，规划并校验动效 |
| [xiaohai-tech-cut](SKILL.md) | 组织剪辑决策、连接两套工具、渲染并交付 |

### 1. 安装三个 Skill

已安装的目录可以保留。下面的命令使用 Codex 自带的安装器获取两个依赖，并克隆本仓库。

```powershell
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skills = Join-Path $homeDir 'skills'
$installer = Join-Path $skills '.system/skill-installer/scripts/install-skill-from-github.py'

if (!(Test-Path "$skills/ai-cut/SKILL.md")) {
    python $installer --repo doublegou/AI-Cut-Skills --path ai-cut
}
if (!(Test-Path "$skills/f-remotion/SKILL.md")) {
    python $installer --repo flyl1u/fly-remotion --path skills/f-remotion
}
if (!(Test-Path "$skills/xiaohai-tech-cut")) {
    git clone https://github.com/12xiaohai/xiaohai-tech-cut.git "$skills/xiaohai-tech-cut"
}
```

如果找不到安装器，可以从上表的链接获取对应目录。确认每个目录下都能直接看到 `SKILL.md`。

### 2. 配置 AI Cut

在同一个 PowerShell 窗口执行。下面使用 Whisper small 和 CPU，跳过 Blender。已配置好 AI Cut 的用户只需检查就绪状态。

```powershell
$cut = Join-Path $skills 'ai-cut/cut'
python -X utf8 -B $cut setup --plan --json
# 仅在尚未就绪时执行下一行
python -X utf8 -B $cut setup --yes --model small --torch cpu --blender skip
```

再次运行第一条检查命令，确认 `ready` 为 `true`。打开新的 Codex 会话，输入 `$xiaohai-tech-cut` 即可调用。

## 怎样录，后期更好剪

- **录屏**　保留鼠标光标，关闭通知。每次点击前稍停一下，操作结果出现后多留两秒。
- **录音**　说错时停两秒，从整句开头重读。保留原声，尽量别提前混入背景音乐。
- **分开录制**　录屏可以比声音长。没有共同参考声时，Codex 需要根据按钮、输入和结果画面安排切点。
- **专有名词**　把产品名、英文缩写和数字随素材一起发来，便于校对字幕。

## 工作流程

1. **准备素材**　[studio.py](scripts/studio.py) 的 `prepare` 阶段探测音视频、尝试比对共同参考声、转写中文并生成 `edit.json`。
2. **确定剪辑**　Codex 根据 [SKILL.md](SKILL.md) 检查素材，校对转写、选择保留的句子和镜头，填写剪辑单并编写 `motion-plan.json`。单独运行准备脚本只会得到中间文件。
3. **渲染成片**　`render` 阶段按剪辑单重排声音与字幕，校验动效计划，再用 [Remotion 模板](assets/film.jsx) 生成标题、框选、局部放大、数值动画和提示音。
4. **回看检查**　检查音画同步、字幕和异常停帧。发布前请重点复核人名、术语、数字及屏幕上的隐私信息。

## 在哪里找成片

每次渲染都会在本期工程下创建新版本目录，如 `v1`、`v2`。需要修改时，告诉 Codex 时间点和想保留的内容，例如「第 12 秒只放大导出按钮，不改原声」。

| 文件 | 内容 |
| --- | --- |
| `v1/film.mp4` | 带字幕和声音的成片 |
| `v1/film.srt` | 可单独编辑的字幕 |
| `v1/rough.json`、`v1/timeline.json` | 粗剪切点与字幕帧时间轴 |
| `v1/motion-plan.json` | 本版动效计划 |
| `v1/qc.json` | 自动质检结果和需要回看的位置 |

## 使用边界

当前模板以横屏科技教程为主，缩放和高亮按剪辑计划执行。转写、剪辑与渲染工具在本机运行。工程目录可能包含原始录屏副本、音频和转写文字，请将私人素材保存在仓库之外。

已用独立视频和合成配音分轨验证转写、剪辑、动效与导出。真人口误、环境噪声和长录屏的同步效果仍需要按素材复核。

## 许可

本仓库采用 [Apache License 2.0](LICENSE)。AI Cut、Fly Remotion、[Remotion](https://www.remotion.dev/license) 及其他依赖各自遵循其许可。
