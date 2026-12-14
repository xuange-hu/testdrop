# testdrop

****AI 生成的 PR 把测试删了、把用例 skip 了，diff 看起来却很干净？testdrop 只读 unified diff，把被删的测试和新增的跳过逐条点名。**** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd testdrop
python -m pip install -e .
python -m testdrop --diff config/pr.diff
python -m testdrop --diff config/pr.diff --format json
python -m testdrop --diff config/pr.diff --fail-on critical
```

第一条命令节选输出：

```text
testdrop report
  scanned   : 12
  findings  : 3
  [critical  ] TD001 pr.diff:3 test file deleted
             evidence: --- a/tests/test_auth.py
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
- `--fail-on` 控制退出码；`none` 恒为 0。

## 热点交叉

2026 热点：skylos 的核心卖点就是「checks deleted or skipped tests before merge」。AI 生成代码的信任危机从这里开始。

## 许可

MIT — xuange-hu
