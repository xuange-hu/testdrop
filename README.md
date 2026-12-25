# testdrop


[![ci](https://github.com/xuange-hu/testdrop/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/testdrop/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/testdrop/releases/tag/v1)

**AI 生成的 PR 把测试删了、把用例 skip 了，diff 看起来却很干净？testdrop 只读 unified diff，把被删的测试和新增的跳过逐条点名。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd testdrop
python -m pip install "testdrop @ git+https://github.com/xuange-hu/testdrop@v1"
python -m testdrop --diff config/pr.diff
python -m testdrop --diff config/pr.diff --format json
python -m testdrop --diff config/pr.diff --fail-on critical
```

第一条命令输出：

```text
testdrop report
  scanned   : 12
  findings  : 5
  [critical] TD001 pr.diff:2 test file deleted
             evidence: --- a/tests/test_auth.py
  [high    ] TD002 pr.diff:4 test assertion removed
             evidence: -    assert token == expected
  [high    ] TD002 pr.diff:5 test assertion removed
             evidence: -    assert user.is_active
  [high    ] TD003 pr.diff:10 test skip introduced
             evidence: +@pytest.mark.skip(reason='flaky')
  [medium  ] TD004 pr.diff:8 test file renamed away
             evidence: a/tests/test_pay.py -> a/legacy/pay_checks.py
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| TD001 | critical | a file under tests/ is removed in the diff |
| TD002 | high | assert line removed from a test file |
| TD003 | high | skip/xfail added to a test |
| TD004 | medium | test file moved outside tests/ |

## 设计要点

- Deletion of a whole test file is critical; removing a single assert is high.
- A rename that moves a test out of tests/ is tracked separately from a pure delete.
- Skip markers are only counted on added lines, so context lines never trigger them.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 热点：skylos 的核心卖点就是「checks deleted or skipped tests before merge」。AI 生成代码的信任危机从这里开始。

## 许可

MIT — xuange-hu
