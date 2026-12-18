# 研究任务与交接

[治理与复核](README.md) · [语义约定](../docs/semantics.md) · [案例登记](cases.toml)

## PV-001　布尔分支的验证条件

**当前状态**　`pybothvc` 已在初始样例上形式重放。源码对应仅有模型说明和有限对照。

- 对象为 [both.py](../examples/both.py)，采用 `boolean-copy-v1` 和 `exact-bool-conjunction-v1`。
- [程序对照](../tests/test_boolean.py)覆盖 54 个函数体、每个四种输入，其中四个函数体满足合取规格。只为登记的一个函数体给出证明。
- [故障对照](../tests/test_evidence.py)检查源码修改、重新固定错误程序、证明损坏、额外公理、目标遗漏和旧记录失效。
- 下一步由 PV-003 处理。不要从一个命题的证明推断翻译器可靠。

## PV-002　消去中间状态

**当前状态**　[`hseq`](../proofs/hseq.mm) 已形式重放。用它解释某种实际语言的顺序执行仍需语义论证。

- 在 `normal-relational-composition-v1` 中固定两个有序前提。分别删除 `$d ph x` 和 `$d ta x`，契约检查与验证器都应拒绝。
- 后续接入语句序列时，先说明何时会执行第二段。提前返回可作为简单反例。

## PV-003　下一步，证明分支翻译保留返回值

**当前状态**　开放。尚未纳入形式重放。

固定 PV-001 的语言边界，令 C 为任意允许的函数体，$\rho$ 为两个布尔输入的环境。分别定义逐语句执行和符号路径求值，证明

$$
\operatorname{run}(C,\rho)
= \operatorname{eval}(\operatorname{translate}(C),\rho).
$$

先证明单次局部复制保持环境解释，再证明守卫求值一致，最后分真、假两条路径证明返回值相同。另行说明把两条路径组合成验证条件时怎样保留后置条件。

**故障见证**　如果错误地让假分支也使用真分支更新后的环境，原例在 (False, True) 上就会出错。

**完成条件**　写出两侧语义、适用范围、证明和能拒绝错误翻译的测试。若只完成纸笔论证或有限枚举，按实际证据登记。即使抽象模型的等式得到证明，Python 源码到该模型的解释仍需交代。

## PV-004　Hoare 层的最小语义

**当前状态**　开放；设计草案见 [docs/hoare-layer.md](../docs/hoare-layer.md)。

- 目标：固定 `imp-int-v0` 的状态、正常结束关系 `Run` 和语义定义
  `Hoare(P, C, Q) ≡ ∀s t. P(s) ∧ Run(C, s, t) → Q(t)`；先把跳过、顺序、条件、循环、后果等规则证成 Metamath 定理。只做部分正确性，终止与异常另列。
- 当前 `set-logic.mm` 的 21 条框架只有命题/一阶谓词逻辑。状态函数、布尔值等需要新的、单独评审的理论输入；不能把新定义当作现有框架的推论。
- 失败见证：给 `while` 加终止性却没有变体，或把总正确性当成部分正确性；忽略“正常结束”把 `return` 之后的语句也算作执行。两者都在 v0 的适用边界中排除。
- 完成条件：定义和规则在固定理论下有机器重放的证明；至少有一个 `imp-int-v0` 程序得到结论为 `Hoare(P, C, Q)` 的定理，并有错程序、错规则和旧证明的负对照。
- PV-003 的翻译正确性仍是独立的开放义务；没有它，定理只关于 `imp-int-v0`，还不是关于 Python 源码的结论。
- 已有抽象的 Hoare 定义与后果规则，见 PV-007；`imp-int-v0` 的 `Run` 与具体规则仍未接上。

## PV-005　Programming from Specifications 的入门例题

**当前状态**　Python 例题与有限对照已加入；证明尚未重放。

- 来源：Morgan, *Programming from Specifications*（第二版），第 4.1 节、练习 4.1、练习 5.3、第 7 章。文件与对照见 [examples/pfs](../examples/pfs/README.md)。
- 覆盖：两个分支（`max2`、`absolute`）、一个简单循环（`factorial`）、一个带不变量和变体的整数平方根（`isqrt`）。它们使用 `@requires`、`@ensures`、`invariant`、`variant` 的元数据表面。
- 当前证据：`tests/test_pfs_examples.py` 在有限输入上与 Python 语义/数学定义对照；规格字符串未解析，未产生形式义务，也未由 Metamath 检查。
- 下一步：将 `max2`/`absolute` 作为最简单的分支目标，待 `imp-int` 语义与 Hoare 层可用后给出 `Hoare(P, C, Q)` 定理；先不做数组和堆。

## PV-006　`imp-int-v0` 参考语义与 VC 生成

**当前状态**　Python 参考模型、前端和有限求值测试已加入；未形式化。

- `program_verification/imp.py`：整数片段 `imp-int-v0` 的表达式/语句 AST、可执行语义、部分正确性的 `vc(statement, post)`。
- `program_verification/frontend.py`：从 PFS 例题的受限 Python 源码读取函数、decorator 规格和循环标注，输出 `pre → vc(body, post)`。不 import/执行目标模块。
- 当前证据：`tests/test_imp.py` 在有限输入上求值四个例题的 VC；改坏分支的 `max2` 被 VC 拒绝；没有 invariant 的循环被解析器拒绝；可执行语义与示例结果对照。
- 开放：这是未验证的参考模型，不是 Metamath 定理；VC 生成器的 soundness、翻译正确性和终止性证明都未做；`variant` 目前只被解析，未生成终止义务。
- 下一步：在 Metamath 里定义与它同形的状态、`Run`、`Hoare`，先证一个分支或顺序规则；或先证 VC 生成器在有限片段上的 soundness。

## PV-007　Hoare 关系层的第一个机器检查规则

**当前状态**　`hoare-conseq` 已由 mmverify 重放；尚未接到 `imp-int-v0`。

- [proofs/hoare.mm](../proofs/hoare.mm)：从固定 set.mm 前缀抽取的完整片段（71 个 `$a`、673 个 `$p`），新增定义
  `Hoare ( P , R , Q ) ≡ ∀s ∀t. ( s ∈ P ∧ s R t ) → t ∈ Q`
  和定理 `hoare-conseq`：`A ⊆ B`、`C ⊆ D`、`Hoare(B,R,C)` 推出 `Hoare(A,R,D)`。
- 证据：`harness/hoare_check.py` 用 mmverify 重放并通过 `hoare.axioms.policy` / `hoare.exports.policy` 审计（71 个公理框架、2 个导出）；`tests/test_hoare_theory.py` 还检查损坏的证明会导致重放失败。
- 尚未做：与 `State`、`Run`、`imp-int-v0` 相接；赋值、顺序、条件、循环规则；`vc_sound`；任何 Python 源码级结论。
- 下一步：在同一个抽取理论里定义状态/转移关系，或先把已经证出的后果规则和抽象关系用于一个具体程序的分支规则。

## PV-008　Hoare 关系层的顺序规则

**当前状态**　`hoare-seq` 已由 mmverify 重放；尚未接到 `imp-int-v0`。

- 在 [proofs/hoare.mm](../proofs/hoare.mm) 中证明：`Hoare(A,R,B)` 与 `Hoare(B,S,D)` 推出 `Hoare(A,(S o. R),D)`；`(S o. R)` 是 set.mm 的关系复合（先 R 后 S）。
- 同时把旧的小片段 `hseq` 在 set.mm 上重新证明为这条规则使用的辅助引理。
- 证据与 PV-007 共用：`harness/hoare_check.py` 重放 `hoare-conseq`、`hoare-seq` 及依赖，policy 期望 71 个公理框架、2 个导出。
- 尚未做：状态/转移语义、赋值、条件、循环、`vc_sound`。下一步可把 `hoare-seq`/`hoare-conseq` 接到具体的 `Run` 定义，或先定义最简状态模型。
