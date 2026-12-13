# 两条证明的语义

[首页](../README.zh.md) · [任务登记](../harness/cases.toml) · [形式契约](../harness/policy/exports.policy)

## 布尔分支

`boolean-copy-v1` 固定函数名、参数和返回注解。以下模式里的大写字母表示待选的局部变量名。

```python
def both(x: bool, y: bool) -> bool:
    r = A
    if B:
        r = C
    return D
```

A 从 x、y 中选择。B、C、D 各自从 x、y、r 中选择。语义假设 x 和 y 的实际类型均为内建 bool，类型注解本身不作运行时检查。每次赋值先在旧环境中读取右侧的值，再更新局部变量 r。守卫求值一次。假分支保留第一次赋值后的环境。调用、对象属性、循环、异常和运算符重载均不在片段内。入口只处理符合上述形状的 AST。

`exact-bool-conjunction-v1` 要求正常返回值等于两个输入的合取。初始环境把 x、y 分别映到命题变量 `ph`、`ps`。[翻译器](../program_verification/boolean.py) 在第一次赋值后取守卫 b，分别求出真、假路径的结果 t、f。令 $Q(v)=(v\leftrightarrow(x\land y))$，验证条件为

$$
\top\to \operatorname{if}(b,Q(t),Q(f)).
$$

在 [both.py](../examples/both.py) 中三者是 $(x,y,x)$。真分支用 `ibar`。假分支用 `pm2.21`、`simpl`、`a1i` 和 `impbid`。两支分别加入共同前提后，由 [ifpimpda](https://us.metamath.org/mpeuni/ifpimpda.html) 合并。证明策略固定在 [pybothvc.rpn](../proofs/pybothvc.rpn) 中，命题由程序重新计算。

[枚举测试](../tests/test_boolean.py) 只执行由固定词表生成的 $2\times3^3=54$ 个函数体。它比较 Python 返回值与符号路径的解释。该检查没有覆盖所有源文件写法、解释器实现或从公式记号到数学真值的每一步。翻译器的普遍可靠性仍是研究问题。

## 顺序组合

`normal-relational-composition-v1` 关注部分正确性。对语句 C，令 $R_C(s,t)$ 表示从 s 执行并正常结束于 t。取

$$
\{P\}\,C\,\{Q\}\quad\equiv\quad
\forall s,t\; ((P(s)\land R_C(s,t))\to Q(t)).
$$

给定两个块的关系 R 和 S 以及中间断言 I，[hseq](../proofs/hseq.mm) 证明以下一阶推理模式。

$$
\frac{P(s)\land R(s,m)\to I(m)\qquad I(m)\land S(m,t)\to Q(t)}
{P(s)\land \exists m\,(R(s,m)\land S(m,t))\to Q(t)}.
$$

`ph ps ch th ta` 依次表示 P、R、I、S、Q，集合变量 `x` 表示中间状态 m。以 `sylan` 接合前提，`expl` 整理合取，[exlimdv](https://us.metamath.org/mpeuni/exlimdv.html) 引入存在量词，`imp` 还原合取前提。`$d ph x` 与 `$d ta x` 使中间变量与首尾断言分离。

这个推理可以用于把顺序执行定义为关系复合的模型。具体语言仍须证明其执行关系满足这个等式。例如遇到提前返回，第二个语句块可能根本不执行。若程序只抛出异常或一直运行，正常结束关系可以为空，部分正确性便无法排除这种情况。

`pybothvc` 与 `hseq` 独立重放。两者共同说明需要哪些机制，尚未连成关于 Python 解释器的可靠性定理。
