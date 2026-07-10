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
testcases/voice/test_voice_commands.py::test_voice_command[hello_meta]
testcases/voice/test_voice_commands.py::test_voice_command[hi_meta]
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
- 当前本地分支可能领先远程，如果推送失败，网络恢复后执行 `git push` 即可。
