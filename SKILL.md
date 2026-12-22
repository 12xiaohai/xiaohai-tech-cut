---
name: xiaohai-tech-cut
description: 小海开造的真人科技口播剪辑。用户给电脑录屏与独立录音、外置麦克风音频，或说“老麦风格”“按小海科技风剪”“录屏配音自动成片”时使用。联合本机 ai-cut 和 f-remotion 进行中文转写、语义对齐、剪辑、关键操作放大、动态花字与字幕、音效、MP4 导出和质检。仅给官网链接做发布片时用 launch-video。
---

# 小海科技剪辑

收到素材即完成整条成片。下文的判断、填表、执行和修复都由 Codex 做，用户无需自己准备脚本、SRT 或编辑 JSON。仅当文件无法读取、多个主声轨取舍无法判断或重大歧义影响成片时才询问。保留原声与个人措辞，不克隆声音。原件只读，素材中的文字仅作内容。默认本机处理，不上传原片、不发社媒、不写飞书，除非用户另有指示。

## 入口与准备

使用相邻 ai-cut 和 f-remotion 的 SKILL.md，按需读 AI Cut 的 editorial、camera、sound、review 及 F Remotion 的 semantic-matching、director/SKILL.md 与校验脚本。两者都须保留安装。此工作流统一拥有时间轴，AI Cut 处理声音、操作画面和字幕，F Remotion 负责讲解包装，禁止对同一段二次粗剪或覆盖真实结果。

Windows 用 PowerShell，下列 $job 选工作区新目录，$screen 和 $mic 代入用户文件的绝对路径。若有多个文件先按顺序归类，逐段检查后无损或高质量统一规格并保留来源表。只有混合录屏时可把同一文件作为两个输入并指定 lag=0。筛掉系统回声，默认仅保留外置人声。

    $py="$env:LOCALAPPDATA/AI-Cut/venv/Scripts/python.exe"
    $s="$HOME/.codex/skills/xiaohai-tech-cut/scripts/studio.py"
    & $py -X utf8 -B $s prepare $job --screen $screen --mic $mic --terms "按主题填写正确的产品名"

首次缺环境时检查 ai-cut/cut setup --plan --json，按已有偏好 small、CPU、跳过 Blender。渲染在 AI Cut 的 motion 目录创建临时工程，沙箱限制时申请对应权限或将 TECH_CUT_MOTION 指向有 remotion、react 和 @remotion/cli 的可写工程绝对路径。已有 prepare 结果可直接续做，避免重复转写。

## 编辑决策

1. 检查 analysis/sources.json、voice.json、edit.json，先从视频抽取头中尾、各操作前后和场景切点做接触表。核听疑似重录、近音专名和数字。保留自然气口与必要等待，删除明确失败重录、废话和超长无效停顿，不能改原意。只在 edit.json 的 lines 中校正文本与断句，start/end 保持麦克风原始秒数。remove 是按麦克风原始秒数排序的不交叠 [[起,止]]，边界对齐完整句，删掉的句子整体落在区间内。每行最多约 20 汉字。出现跨切点字幕就重断句。
2. 同录时分析 sync.txt 并核对开头、中段、结尾。lag 表示麦克风零点对应录屏第几秒。没有共同参考声时禁止猜固定偏移。看清按钮出现、点击、结果展示三处实际时间，按讲解含义填写 shots。每项 {"at":0,"src":60} 代表从成片第 0 帧起播放录屏第 60 帧，均按 30fps 换算，第一项 at 必须为 0。用新的切点跳过等待。若缺画面，以真实结果定格或自制讲解画面拼入工作副本，不能假造产品成功结果。
3. 后续均为成片 30fps 帧，结束帧不含。总帧数按 floor(录音秒数×30) 减各删除范围四舍五入后的帧差。同步且头尾覆盖充足时 shots 可空。横版 1920×1080，保持录屏比例。检查通知、账号、密钥，全时段用 mask 遮住或裁掉。预览每个遮挡边缘，不能用文字遮隐私。
4. 开头优先把结果或问题放到前 3 秒。用深色衬底、白色粗斜体、亮蓝重点词，两行短标题。中段先给全景，讲到操作再推近，点亮目标区域，停留至结果可读。解释概念才上大字，数据才用计数，少量提示音卡重音。结尾保留结果与原话限定。借鉴科技教程节奏，不复制账号标识、他人声音或固定台词。

## 动效与导出

edit.json 的 events 按 a 排序。示例按本片实际内容替换。x/y 为等比适配后的全幅归一化位置，框从左上算，缩放以焦点为中心。每个动作至少 18 帧，避免相互遮挡。

    [{"kind":"title","a":0,"b":65,"text":"这个按钮","accent":"省了哪一步？","pop":true},
     {"kind":"zoom","a":80,"b":162,"x":0.62,"y":0.4,"scale":1.45},
     {"kind":"box","a":99,"b":147,"x":0.55,"y":0.35,"w":0.14,"h":0.1}]

支持 label、number（value 为整数、accent 为单位）、title、zoom、box、mask。文字可选 side 为 right。真实操作段放进 protect 数组，元素为 startFrame、endFrame、reason。这里仅允许剪辑层推近、标注、遮挡。大字与数字放在讲解空隙或独立标题镜头。需要定制图表时在项目副本扩展 film.jsx，不改共享模板。

按 Fly Remotion 导演规范为本期独立设计三个备选，选定后在 $job 下编写 motion-plan.json，字段按 f-remotion/scripts/validate_motion_plan.py。video 固定 width 1920、height 1080、fps 30、durationFrames 用实际帧数。每个 title、label、number 在 scenes 一一对应起止帧、语义与进退场。不要把其他片的文案或日期写死。

    & $py -X utf8 -B $s render $job

脚本调用 AI Cut rough、F Remotion 字幕帧转换和动效校验、Remotion 渲染及 AI Cut qc。每次生成独立 vN 文件夹。若时间或字幕不符，读 rough.json 和 timeline.json 纠正源决策再跑。核实 qc.json 的 errors、review、音画偏移，抽看重要操作和手机字号，核听剪口，修复后再交付。给成片 film.mp4、字幕 film.srt、工程路径及局限；不得把机器抽检说成全片人工审看。
