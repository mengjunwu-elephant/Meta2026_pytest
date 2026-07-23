# Meta2026 Pytest Automation

Meta2026 是仿生宠物猫自动化测试工程，当前框架基于 `Python + pytest + Allure`，用于覆盖语音指令、触摸反馈、串口日志解析和动作结果断言。

## 当前能力

- 语音指令测试：播放指定 mp3，等待串口返回协议码，并断言眼部动画、音频播放、电机角度日志。
- 触摸反馈测试：通过弹窗提示测试员执行触摸动作，采集串口响应日志并断言动作反馈。
- 离线日志解析测试：使用 `doc` 中保存的串口 `.DAT` 日志验证解析规则。
- Allure 报告：每个关键步骤使用中文 `allure.step`，并附加期望配置、串口日志、断言结果和运行日志尾部。
- 文件日志：运行日志输出到 `results/metacat.log`。

## 目录结构

```text
Meta2026_pytest/
  common1/                  # 公共封装层
    action_feedback.py       # 触摸反馈执行封装
    audio_player.py          # 音频播放封装
    config_loader.py         # YAML配置加载和常量解析
    log_assertions.py        # 串口日志断言和电机日志解析
    metacat_constants.py     # 协议常量
    report_utils.py          # Allure附件封装
    serial_client.py         # pyserial实时串口读取
    voice_command_runner.py  # 语音指令执行封装
  doc/                       # 协议、需求和串口样例日志
  test_data/                 # YAML期望配置
    voice_expectations.yaml
    touch_expectations.yaml
  testcases/
    voice/                   # 语音测试用例
    touch/                   # 触摸测试用例
    test_log_parser_offline.py
  tools/                     # 历史工具脚本
  voice_audio/               # 语音音频资源
    中文/
    英文/
  main.py                    # 自动化测试主入口
  conftest.py                # pytest fixtures和命令行参数
```

## 环境准备

建议使用 Python 3.10+。

```bash
pip install -r requirements.txt
```

依赖包括：

- `pytest`
- `allure-pytest`
- `pyserial`
- `pygame`
- `openpyxl`
- `PyYAML`

如果要生成 HTML 报告，还需要本机安装 Allure Commandline。

## 主入口用法

交互式选择测试类型：

```bash
python main.py
```

直接运行语音测试：

```bash
python main.py --suite voice --serial-port COM6
```

运行单条语音用例：

```bash
python main.py --suite voice --case hi_meta --serial-port COM6
python main.py --suite voice --case hello_meta --serial-port COM6
```

运行触摸测试：

```bash
python main.py --suite touch --serial-port COM6
```

运行单条触摸用例：

```bash
python main.py --suite touch --case touch_head_short --serial-port COM6
```

运行离线日志解析测试：

```bash
python main.py --suite offline
```

运行全部测试：

```bash
python main.py --suite all --serial-port COM6
```

## Pytest 直接运行

语音测试：

```bash
pytest testcases/voice/test_voice_commands.py --metacat-serial-port COM6 --alluredir=results/allure-results
```

筛选单条语音：

```bash
pytest testcases/voice/test_voice_commands.py -k hi_meta --metacat-serial-port COM6 --alluredir=results/allure-results
```

触摸测试：

```bash
pytest testcases/touch/test_touch_feedback.py --metacat-serial-port COM6 --alluredir=results/allure-results
```

离线日志解析：

```bash
pytest testcases/test_log_parser_offline.py --alluredir=results/allure-results
```

## 串口参数

默认波特率是 `115200`。可以通过命令行指定：

```bash
python main.py --suite voice --serial-port COM6 --baudrate 115200
```

也可以使用环境变量：

```bash
set METACAT_SERIAL_PORT=COM6
set METACAT_BAUDRATE=115200
pytest testcases/voice/test_voice_commands.py
```

未配置串口时，实机用例会自动 `skip`。

## Allure 报告

执行测试时生成原始结果：

```bash
python main.py --suite voice --case hi_meta --serial-port COM6 --allure-dir results/allure-results
```

生成并打开报告：

```bash
allure serve results/allure-results
```

或生成静态报告：

```bash
allure generate results/allure-results -o results/allure-report --clean
```

## 用例参数化

语音用例入口是参数化测试：

```text
testcases/voice/test_voice_commands.py::test_voice_hello_meta
testcases/voice/test_voice_commands.py::test_voice_hi_meta
```

触摸用例入口也是参数化测试：

```text
testcases/touch/test_touch_feedback.py::test_touch_feedback[touch_head_short]
testcases/touch/test_touch_feedback.py::test_touch_feedback[touch_back_short]
testcases/touch/test_touch_feedback.py::test_touch_feedback[touch_head_fixed_actions]
```

新增用例时优先维护 YAML，再把 case key 加入对应测试文件的参数列表。

## 协议常量

协议常量集中维护在：

```text
common1/metacat_constants.py
```

当前唤醒协议：

```python
WAKE_PROTOCOL = "4F 00 01 01 5B"
```

YAML 中可以直接引用常量名：

```yaml
expected_protocol: "WAKE_PROTOCOL"
```

加载配置时会自动解析为真实协议值。

## 当前样板用例

语音：

- `hello_meta`
- `hi_meta`

触摸：

- `touch_head_short`
- `touch_back_short`
- `touch_head_fixed_actions`

`touch_head_fixed_actions` 需要固定动作固件开启后再执行，否则会跳过。

## 注意事项

- 当前仍是初版框架，尚未展开全部中英文语音指令和全部触摸场景。
- 当前 motor 断言主要校验电机日志存在、次数和角度范围，后续可升级为动作顺序和精确角度断言。
- `results/`、`.pytest_cache/`、`__pycache__/` 等运行产物已被 `.gitignore` 排除。
## 全量中英文语音测试执行步骤

当前语音测试共覆盖 90 条音频：中文 52 条、英文 38 条，对应 34 类设备协议行为。每条用例先用源语言唤醒，再切换到目标语言，最后播放并验证目标指令。英文目标的主路径是“你好，米塔 → 切换英文 → 目标英文指令”；中文目标的主路径是“hi, Meta → Switch to Chinese → 目标中文指令”。如果设备已经处于目标语言，框架会改用目标语言唤醒确认并直接执行目标指令。

### 1. 安装依赖

建议使用 Python 3.10 或更高版本，在项目根目录执行：

```powershell
pip install -r requirements.txt
```

生成和查看 HTML 报告还需要本机安装 Allure Commandline。

### 2. 执行离线检查

先检查配置完整性、角度日志解析、随机动作次数、摆尾周期和固定角度误差：

```powershell
pytest -q testcases/test_log_parser_offline.py
```

离线检查不需要连接设备。测试应显示全部通过，并确认配置包含中文 52 条、英文 38 条音频。

### 3. 准备实机

1. 打开 MetaCat 并确认设备处于中文模式。
2. 将设备串口连接到电脑，确认串口号，例如 `COM6`。
3. 确认电脑扬声器可以正常播放 `voice_audio` 目录下的 MP3。
4. 测试期间不要手动触摸设备或播放其他声音，避免产生额外动作日志。

### 4. 执行中文语音用例

```powershell
python main.py --suite voice --language zh --no-interactive-case --serial-port COM6
```

该命令执行全部 52 条中文音频。也可以直接使用 pytest：

```powershell
pytest testcases/voice/test_voice_commands.py --voice-language zh --metacat-serial-port COM6 --alluredir=results/allure-results
```

### 5. 执行英文语音用例

```powershell
python main.py --suite voice --language en --no-interactive-case --serial-port COM6
```

该命令执行全部 38 条英文音频。每条英文用例的主路径为“你好，米塔 → 切换英文 → 正式指令”；若设备已经处于英文模式，则使用“hi, Meta → 正式指令”的兜底路径。也可以直接使用 pytest：

```powershell
pytest testcases/voice/test_voice_commands.py --voice-language en --metacat-serial-port COM6 --alluredir=results/allure-results
```

### 6. 执行全部中英文用例

```powershell
python main.py --suite voice --no-interactive-case --serial-port COM6
```

### 7. 按条件执行

执行单条用例：

```powershell
python main.py --suite voice --case look_away --serial-port COM6
```

执行指定协议下的全部中英文同义指令：

```powershell
python main.py --suite voice --protocol "4F 01 01 0E 1D" --no-interactive-case --serial-port COM6
```

只执行包含随机动作的用例：

```powershell
python main.py --suite voice --category random_action --no-interactive-case --serial-port COM6
```

只执行休眠、静音、语言切换和唤醒词学习等状态型用例：

```powershell
python main.py --suite voice --category stateful --no-interactive-case --serial-port COM6
```

直接使用 pytest 标记筛选：

```powershell
pytest testcases/voice/test_voice_commands.py -m language_zh --metacat-serial-port COM6
pytest testcases/voice/test_voice_commands.py -m language_en --metacat-serial-port COM6
pytest testcases/voice/test_voice_commands.py -m random_action --metacat-serial-port COM6
pytest testcases/voice/test_voice_commands.py -m stateful --metacat-serial-port COM6
```

### 8. 生成 Allure 报告

测试结果默认写入 `results/allure-results`。执行完成后查看报告：

```powershell
allure serve results/allure-results
```

或生成静态报告：

```powershell
allure generate results/allure-results -o results/allure-report --clean
```

### 9. 查看动作角度结果

含电机动作的用例会在运行日志和 Allure 的“电机逐次角度汇总”附件中记录：

- 电机部位：`head`、`neck`、`tail`
- 本次动作序号
- 目标角度和设备实际角度
- 目标与实际角度误差
- 实际运动速度

固定动作按动作表顺序校验，实际角度默认允许误差为 ±2°。随机动作校验动作次数和 `-45°～45°` 范围，不要求连续执行时必须产生不同角度。摆尾动作按完整的左右往返周期统计。

如果未提供 `--serial-port` 或 `--metacat-serial-port`，实机用例会显示为 `skipped`，不是设备功能通过。
