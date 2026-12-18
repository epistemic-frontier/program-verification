# Hoare 层：第一张设计草图

状态：草案，2026-12-18。它给 [PV-004](../harness/tasks.md) 定界，不声明任何新的已证结果。

## 目标

现在有两个孤立的证明结果：

- `pybothvc`：从某个源码重新算出的命题公式可以证明；
- `hseq`：关系复合时消去中间状态的一条一阶推理。

下一步不是继续增加孤立的 VC，而是让最终结论成为一个关于程序的 Hoare 三元组：

```text
Hoare(P, C, Q)  ≡  ∀s t. P(s) ∧ Run(C, s, t) → Q(t)
```

`Run(C, s, t)` 表示程序 `C` 从状态 `s` 正常结束于 `t`；`P`、`Q` 是状态上的谓词。先只做**部分正确性**：不终止或异常结束的执行不产生可用的 `t`。终止、异常都要作为另外的陈述处理。

最后由 Metamath 检查的定理，结论应当直接是 `Hoare(P, C, Q)`。只证明一个叫 VC 的公式、再由人相信它对应程序，只是测试，不是证明。

## 核心语言 `imp-int-v0`

不直接把 Python 语法嵌入 Metamath。PFS 例题以整数和比较为主，第一版核采用整数
片段（布尔值只作为条件，不作为变量）：

```text
e ::= x | n | -e | e1 + e2 | e1 - e2 | e1 * e2 | e1 // e2 | e1 % e2 | f(e...)
b ::= true | false | ¬b | b1 ∧ b2 | b1 ∨ b2 | e1 < e2 | e1 <= e2 | ...
c ::= skip | x := e | c1 ; c2
    | if b then c1 else c2
    | while b do c
```

- 状态是固定有限变量集合到整数的函数；`//`、`%` 按 Python 的 floor 语义，除数为零不在正常执行之中。
- `f` 只是规格里的纯数学函数（如 `fact`），不是程序调用。函数体先规范化为单出口。
- `Run` 是正常结束的大步关系；`while` 的语义取最小归纳关系，发散没有推导。
- 开始只有整数变量和这些构造。函数调用、异常、提前 `return`、容器、对象都后加。
- Python 只负责把受限片段翻译成核程序。翻译正确性（PV-003）是独立的义务。

先要核程序语言，是因为 Hoare 规则只依赖程序的构造与语义。把 Python 的赋值、分支、循环翻译到核，可以把 Python 语义的复杂性和程序逻辑分开；同一个核以后也可以接别的前端。

## 要证的规则（先全是部分正确性）

- 跳过：`{P} skip {P}`
- 赋值：`{P[e/x]} x := e {P}`
- 顺序：由 `{P} c1 {R}` 与 `{R} c2 {Q}` 得到 `{P} c1 ; c2 {Q}`
- 条件：`{P ∧ e} c1 {Q}` 与 `{P ∧ ¬e} c2 {Q}` 得到 `{P} if e then c1 else c2 {Q}`
- 循环：`{I ∧ e} c {I}` 得到 `{I} while e do c {I ∧ ¬e}`
- 后果：加强前置条件、减弱后置条件

两者都必须是关于上面 `Run` 语义的定理，而不是新的公理。`hseq` 是顺序规则在关系层面的一步；完整规则还要说明 `Run(c1 ; c2)` 正好是关系复合，并且只有 `c1` 正常结束才进入 `c2`。

Hoare 层不应只有规则。还需要一个只对带标注程序定义的 VC 生成，并证明：

```text
如果生成的义务都成立，那么 Hoare(P, C, Q) 成立。
```

这可以写成 `vc_sound`（或 `wp_sound`）定理；也可以让生成器直接输出使用上述规则的证明，即 proof-producing，最后结论仍是 `Hoare(P, C, Q)`。无论哪种，Python 中的生成器都留在 TCB 外。

## 语义基础（2026-12-18 更新）

起初设计过一个从 set.mm 抽取集合论闭包的版本，把前置/后置条件写成状态集合。
现在改为更小的第一层：`metamath-logic` 提供一阶谓词逻辑；状态是显式 setvar，
前置、关系、后置条件是 wff 变量。顺序规则的关系复合直接写成存在量词
`E. w (ps /\ th)`，因此目前不需要集合论公理，也不再提交抽取出的 `.mm` 闭包。

这一层足够表达 `hoare-conseq`、`hoare-seq` 这类与具体状态无关的规则。要把
`imp-int-v0` 的整数状态、赋值、`while` 以及 `Run` 接进来，仍需另外定义状态和
求值语义；那时再决定是否引入集合论或其他基础。不能只靠改名字。

## Python 侧：规格只是声明，不是运行时装饰

边界是：decorator **只记录规格元数据**，不包裹函数、不在 import 时证明、不改变运行行为。验证器从源码 AST 读取；不 `exec`/`eval` 用户的表达式。循环不变量不是函数 decorator，用 no-op marker `invariant("...")`、`variant("...")`；前端识别后把它们当 ghost 语句擦除。

`program_verification/contracts.py` 目前只有这层元数据存储（`requires`、`ensures`、`invariant`、`variant`），还没有解析器或验证结论。将来需要：

- 一个小的规格表达式语法，解析成可序列化的 IR，而不是任意 Python；契约是数据，带 canonical form、源码 span 和摘要；
- 明确 `result`、`old(...)`、作用域等含义；
- 可选的运行期检查只作测试辅助，不替代证明；
- 不要把 decorator 设计成 wrapper、隐式断言或 import 时的验证器。

## 推进顺序

1. 固定 `imp-int-v0` 的语法、状态和 `Run` 语义；确定语义基础。
2. 在 Metamath 证明 `Hoare` 的定义和最少规则：后果、顺序、条件、循环、赋值。赋值依赖状态函数及更新，可能最后才做。
3. 接 PV-003：证明受支持的 Python 片段到核程序的翻译保持语义。
4. 做一个从源码到 `Hoare(P, C, Q)` 的竖直切片（例如带循环的 `sum_to_n`），由 proof-producing VCG 产生最终定理；加入错程序、错翻译、缺变量约束和旧证明的负对照。
5. 之后再加契约解析、自动证明和更多语言构造。堆和可变对象以后另设 separation logic 层，不在 v0。

## 已有的可执行参考模型

`program_verification/imp.py` 有 `imp-int-v0` 的 AST、可执行语义和部分正确性的
VC 生成；`program_verification/frontend.py` 从当前 PFS 例题的 Python 源码读取
函数、decorator 规格和循环标注，产生同样的 AST 和 `pre → vc(body, post)`。
`tests/test_imp.py` 只在有限输入上求值 VC，并检测一个改坏的分支；这不是
Metamath 证明，也没有证明 VC 生成器的 soundness。

## 第一个机器检查的 Hoare 层

[`proofs/hoare`](../proofs/hoare/) 现在是依赖 `metamath-logic` 的 ProofScaffold
原生单元 `metamath-hoare`，不再携带从 set.mm 抽取的逻辑闭包。它只新增：

- 带状态变量的 `Hoare ( s , t , ph , ps , ch ) ≡ ∀s ∀t ( ( ph /\ ps ) → ch )`；
- 辅助引理 `hseq`；
- `hoare-conseq`：由 `∀s(ph → ps)`、`∀t(th → ta)`、`Hoare(s,t,ps,ch,th)`
  推出 `Hoare(s,t,ph,ch,ta)`；
- `hoare-seq`：由 `Hoare(s,w,ph,ps,ch)`、`Hoare(w,t,ch,th,ta)`
  推出 `Hoare(s,t,ph,E. w (ps /\ th),ta)`。

这里状态是显式的 setvar，前置和后置条件是 wff 变量；顺序规则中的关系复合直接写成
`E. w (ps /\ th)`。这是纯一阶逻辑的 Hoare 规则，不再使用集合成员关系或集合论的
关系复合；公理与命题/谓词引理由 `metamath-logic` 依赖提供。验证命令见
[proofs/hoare/README.md](../proofs/hoare/README.md)。

`metamath-logic` 0.0.8 的发布版未导出谓词定理标签，因此 uv 依赖钉在 v0.0.8 的导出
修复提交 `48ccda16249f124c78a096028dac5fc6269d6137`。它还没有接到 `imp-int-v0`
的 `State` 和 `Run`，也没有得到关于 Python 源码的定理。

## 现在不宣称

- Python 参考模型已经实现，但没有在 Metamath 里定义 `imp-int-v0` 的语义，没有证明 `vc_sound`，也没有完成 PV-003；
- 已重放的是抽象关系层的 `hoare-conseq`、`hoare-seq` 及辅助 `hseq`；`contracts.py` 本身不解析规格，前端解析也不产生经过检查的程序正确性结论；
- 本草案中没有机器证明的部分仍只是方向。
