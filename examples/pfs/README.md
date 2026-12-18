# Programming from Specifications 的入门例题

这里的小例子取自 Carroll Morgan 的 *Programming from Specifications*
（第二版，1994；作者网页版）。中文译本通常题作《从规范出发的程序设计》。
书的[第二版网页版](https://www.cs.ox.ac.uk/publications/books/PfS/)
可以下载，[中译本译者序](https://math.pku.edu.cn/teachers/qiuzy/books/pfs-trans.htm)
也介绍了它。

| 例子 | 书中的位置 | 验证的构造 |
|---|---|---|
| [max2](max2.py) | 第 4.1 节，两个整数的最大值 | `if` / alternation |
| [absolute](absolute.py) | 练习 4.1，`x := abs y` | `if` / alternation |
| [factorial](factorial.py) | 练习 5.3，阶乘 | 带不变量和变体的 `while` |
| [isqrt](square_root.py) | 第 7 章，整数平方根 | `while`、`if`、不变量、变体 |

这些函数把书里的守卫命令改成普通的 Python `if`/`while`；书中的 `F` 是初始
值，这里的 `fact(...)` 和 `result` 只出现在规格字符串中。循环内的
`invariant(...)`、`variant(...)` 是运行期 no-op 的标记，不是断言。

## 现在的状态

- 函数可执行；`tests/test_pfs_examples.py` 对它们做有限输入对照。
- `@requires`、`@ensures` 和循环标记仍只是 `program_verification/contracts.py`
  里的元数据；`program_verification/frontend.py` 会从源码 AST 重新读取它们，
  翻译成 `imp-int-v0`，并由 `program_verification/imp.py` 生成
  `pre → vc(body, post)`。现在只有有限输入上的 VC 求值，没有 Hoare 证明。
- 这些例题是 [PV-004](../../harness/tasks.md) 和 PV-006 的目标程序；它们只提供
  测试与 demo，不提供程序级结论。

运行：

```sh
uv run --locked python -m unittest tests.test_pfs_examples -v
uv run --locked python -m unittest tests.test_imp -v
```
