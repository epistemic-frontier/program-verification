# 程序验证

[English](README.md) · [程序语义](docs/semantics.md) · [Harness 治理](harness/README.md) · [研究任务](harness/tasks.md)

一份数学证明，凭什么能够说明手头这份程序满足规格？本项目从一个很小的 Python 片段开始，分别检查程序、执行模型、规格和形式证明之间的联系。

[ProofScaffold](https://github.com/epistemic-frontier/proof-scaffold) 提供构造、链接和检查证明的工具。本仓负责程序语义、语言翻译，以及对具体程序作出判断时需要的证据。两个仓库独立演进，分工见 [Project 031 中文稿](https://github.com/epistemic-frontier/proof-scaffold/blob/5aa6e0dfc7e4a45767d704d281ad11c2917f57be/projects/031-program-verification-boundary.zh.md)。

## 从五行代码开始

```python
def both(x: bool, y: bool) -> bool:
    r = x
    if r:
        r = y
    return r
```

约定两个输入确为内建布尔值，返回值应当等于它们的合取。在仓库根目录用 Python 3.11 以上版本和 uv 运行

```sh
uv run --locked python -m harness.check
uv run --locked python -m unittest discover -s tests -v
```

第一条命令读取[示例源码](examples/both.py)，从语法树重新生成验证条件，核对公理和两项定理的契约，再调用 mmverify 检查全部证明。只需锁定的 ProofScaffold 0.0.15，无须修改任何上游仓库。第二条命令运行有限对照和故障测试。

试想把分支中的 `r = y` 改成 `r = x`。旧证明仍然能通过旧命题的检查。新程序在输入 `(True, False)` 时却返回 True。测试会检查两道防线，先识别源码变动，再确认即使更新了源码摘要，旧证明也无法证明新命题。

## 如何读结果

| 证据 | 适用范围 |
|---|---|
| `pybothvc` | 该函数对应的命题逻辑验证条件有 Metamath 证明。 |
| [`hseq`](proofs/hseq.mm) | 以正常结束关系解释顺序组合时，可以用一阶逻辑消去中间状态。保留两个前提和两项变量分离条件。 |
| 有限对照 | 54 个函数体各运行四组输入，216 次执行与模型一致。其中四个函数体实现了合取。 |
| 开放问题 | 从源码到公式的普遍可靠性、异常、终止性和通用 Python 的正确性。 |

成功重放产生 `build/examples.mm` 和 `build/evidence.json`。记录包含输入、证明文件、定理陈述和契约的摘要。当前只做单验证器重放，未作 ProofScaffold 发布验收或程序级认证。

下一步 Hoare 层的设计草案见 [docs/hoare-layer.md](docs/hoare-layer.md)。

第一批取自 Morgan《Programming from Specifications》的入门例题见 [examples/pfs](examples/pfs/README.md)。

第一批机器检查的 Hoare 规则是 [proofs/hoare](proofs/hoare/README.md) 里的 ProofScaffold 单元，依赖 `metamath-logic`；可用 `uv run --locked skfd verify proofs/hoare/hoare.mm --require metamath-logic --require metamath-prelude --level 1` 验证。

下一步见[研究任务](harness/tasks.md)。[证明来源](proofs/README.md)列出固定的 set.mm 片段及其提取方式。
