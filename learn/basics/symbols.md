# 看见一个符号，先问它在哪种语言里

[基础课](README.md)　·　[回到专题](../README.md)　·　[专题首页](../../README.md)

按语言整理了 173 个常见写法。比如同一个等号，在 JavaScript 的 `count = 2` 中给变量一个值，在 SQL 的 `WHERE count = 2` 中判断两边是否相等。先认出代码框属于哪种语言，再查符号。表格中的短句用来说明写法，有些需要放回函数、网页或终端中才可运行。

[第一天会遇到的术语](#syntax-core)　·　[Python](#syntax-py)　·　[SQL 查询与写入](#syntax-sql)　·　[JSON 数据](#syntax-json)　·　[URL 与 HTTP 报文](#syntax-net)　·　[终端、Bash 与 PowerShell](#syntax-shell)　·　[配置文件与环境变量](#syntax-config)

<a id="syntax-core"></a>

## 第一天会遇到的术语

[参考文档](https://developer.mozilla.org/en-US/docs/Glossary)　·　[Python 术语](https://docs.python.org/zh-cn/3/glossary.html)　·　[函数与参数](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Functions)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `源代码` | 程序员写下、可以修改的文字 | `hello.html` | 编辑器里保存的是文件。浏览器读完文件画出页面，按钮被点后的页面可能和文件初始内容不同。 |
| `运行` | 让对应程序读入并执行这些指令 | `python hello.py` | python 是处理这类文件的程序，空格后是交给它的文件名。保存文件与执行文件是两个动作。 |
| `语法` | 某种语言允许的书写规则 | `print("海")` | Python 里这条语句能显示海。少写右括号时语法就不完整，先检查成对的符号和缩进。 |
| `标识符` | 给变量、函数等取的名字 | `bookCount` | 可以读作书的数量。程序靠一致的拼写找到它。多数示例语言把大小写区别开。 |
| `关键字` | 由语言预先规定含义的词 | `return` | 把结果交回调用处。在 JavaScript 函数里可用它返回结果，不能随意用它做变量名。 |
| `值与类型` | 实际数据，及这种数据能怎样使用 | `2 和 "2"` | 左边是数字，右边是一个字符组成的字符串。两者打印出来很像，参与加法的结果可能不同。 |
| `变量与赋值` | 给数据取名字，给名字指定当前的值 | `count = count + 1` | 这里假定 count 原来是 2，先算右边得到 3，最后让左边的 count 代表 3。 |
| `字面量` | 直接写进程序的一个值 | `30、"海"、true` | 这三个 JavaScript 例子分别是数字、文字和布尔值，直接看就知道是哪个值，无需先查变量。 |
| `表达式` | 能算出一个值的代码 | `price * count` | 在单价 30、数量 2 时，这段表达式算出 60。它可以放在赋值的右边，还能作为另一个函数的输入。 |
| `语句与代码块` | 一条完整指令，以及需要一起执行的多条指令 | `if (n > 0) { show(n); }` | JavaScript 里这是一条条件语句，花括号围出满足条件时要执行的块。 |
| `布尔值` | 表示是或否的值 | `2 >= 2` | 问题是二是否至少为二，结果为真。进入 if 对应的分支只说明条件成立，不说明其他操作必然成功。 |
| `字符串与字符` | 有顺序的一段文字，以及里面的一个文字单位 | `"A17"` | 这里有三个简单字符。书号中出现数字也可保留文字形式，避免丢掉开头的零。 |
| `数组与下标` | 顺序放置多个值，按位置取一个 | `["海", "山"][0]` | JavaScript 和 Python 都从编号 0 开始，这里得到海。数组长度为 2，最后的下标是 1。 |
| `对象与属性` | 把相关数据放在一起，按名字取其中一项 | `book.title` | 在 JavaScript 里，book 可以表示一本书，title 是其中一个属性。点号把目标和属性名连起来。 |
| `函数` | 一段可反复执行、能接收输入的步骤 | `twice(3)` | 假设 twice 负责把数字加倍，这次调用传入 3 得到 6。只写下函数定义还没有执行它里面的步骤。 |
| `形参与实参` | 定义时预留的位置和调用时实际交来的值 | `function twice(n) { return n * 2; }` | 这里 n 是形参。调用 twice(3) 时，3 就是实参，本次执行中的 n 代表 3。 |
| `返回值与输出` | 交回给调用者的数据与人能看到的结果 | `const y = twice(3);` | 如果函数返回 6，y 就能接到它。要在控制台看到这个值，还可以写 console.log(y)。 |
| `回调` | 把一个函数交给其他代码，由它决定何时调用 | `button.addEventListener("click", save)` | 登记时传 save 这个函数，点击时才执行。也有回调立即执行，例如数组逐项转换时所用的函数。 |
| `作用域` | 某个名字可以被找到的代码范围 | `function f(x) { return x; }` | 这里的 x 是 f 内部的参数。调用结束后，外面通常不能按这个名字直接读取本次的 x。 |
| `类与实例` | 类描述一类对象，每次按它创建的具体对象叫实例 | `Shelf a = new Shelf(2);` | 这是 Java 写法。再创建一个起始库存为 5 的书架，它和第一个书架可以有各自的库存。 |
| `方法` | 属于对象或类的一项操作 | `shelf.take(1)` | 找出 shelf 这个书架提供的 take 操作，传入 1。能否拿到一本要看方法内部的判断。 |
| `引用` | 通过名字找到一个已有对象的方式 | `const b = a;` | 若 a 指向一个 JavaScript 对象，两者会指向同一对象。经 b 改属性，从 a 读也能看见。 |
| `异常与调用栈` | 程序走到不能按普通路径继续的情况，以及它如何来到这里 | `main → load → parse` | parse 报错时，先读错误类型和消息，再沿调用记录找自己能修改的文件与行号。箭头表示调用顺序。 |
| `模块与包` | 可以引用的一组代码，以及组织、分发代码的单位 | `import math` | 这个 Python 示例让当前文件可以使用 math 模块。一个可安装的包也可能提供好几个模块。 |
| `依赖与版本` | 运行或构建需要借用的其他代码，以及所用的具体版本 | `应用 → A → B` | 应用直接用 A，A 又需要 B。B 可以通过 A 间接影响你的程序，复现实验要留意它们的版本。 |
| `编译与解释` | 将程序转换为另一种表示，或逐步执行它 | `javac Shelf.java` | 这条命令先生成字节码文件。随后由 Java 虚拟机运行，运行中还可能继续编译优化。 |
| `终端与命令行` | 输入命令和读取输出的地方 | `PS …> python --version` | 这里 PS 和箭头是窗口给的提示，只输入后面的命令。网页里的开发者控制台通常接收 JavaScript。 |
| `路径与工作目录` | 文件的位置，以及相对路径从哪儿开始找 | `practice/check.py` | 假设当前就在项目目录，依次找 practice 目录和里面的文件。换了当前目录，同样的文字可能找不到文件。 |
| `环境变量` | 程序启动时能读取的一组外部设置 | `PORT=8000` | 这表示名为 PORT 的设置取值 8000。程序要主动读取并使用才会改变监听端口，各终端的设置写法不同。 |
| `进程与线程` | 正在运行的一份程序和其中执行指令的路径 | `一个服务进程 → 两个工作线程` | 这是可能的一种组织方式。两个线程能共享该进程的数据，因此同时更新一个计数时需要协调。 |
| `客户端与服务器` | 在一次交流中发起请求的一方和提供处理的一方 | `浏览器 → 图书服务` | 浏览器请求书名时是客户端，程序答复时是服务端。服务再向其他程序查询时也会成为客户端。 |
| `地址与端口` | 找到一台主机，再找到其中愿意接收连接的程序 | `http://127.0.0.1:8000/` | 本机回环地址指正在使用的这台电脑。写了端口也得先有程序在本机该端口等请求。 |
| `接口与路由` | 两端约好的调用方式，以及服务如何找到对应的处理程序 | `GET /books/17` | 约定用 GET 读取一本书。服务按方法和路径选择函数，再根据书号找数据。 |
| `请求与响应` | 发过去的问题和收到的答复 | `GET /books/17 → 200 + 书名` | 左边是读取请求。右边用 200 表示成功，实际书名在响应内容里。 |
| `同步与异步` | 发起操作后，当前流程如何等待结果 | `请求书名 → 处理点击 → 展示书名` | 异步发起后可以把执行机会让给其他任务，结果就绪再继续。它本身不保证更快完成。 |
| `状态与事件` | 当前记住的数据和触发一次动作的事情 | `数量 1 → 点击加号 → 数量 2` | 数量是状态，点击是事件，根据新的数量更新文字是渲染的一部分。 |
| `序列化与解析` | 把数据变成可保存或传输的形式，再按规则读回来 | `JSON.parse('{"id":17}')` | 把 JSON 文字读成 JavaScript 对象。读回来后才能用 .id 直接取到数字。 |
| `字节与编码` | 字节是数据单位，编码规定怎样把文字表示为字节 | `"书" → E4 B9 A6` | 这个汉字用 UTF-8 表示为三个字节，右边每两位十六进制数表示一个字节。 |
| `测试与断言` | 给出输入，将实际结果和事先写下的预期比较 | `assert twice(3) == 6` | 用 Python 测这个具体输入。通过后再换成 0、负数和不允许的输入，才能发现更多边界问题。 |

<a id="syntax-py"></a>

## Python

[从一段完整代码学起](python.md)　·　[参考文档](https://docs.python.org/zh-cn/3/tutorial/controlflow.html)　·　[数据结构](https://docs.python.org/zh-cn/3/tutorial/datastructures.html)　·　[类](https://docs.python.org/zh-cn/3/tutorial/classes.html)　·　[错误与异常](https://docs.python.org/zh-cn/3/tutorial/errors.html)　·　[异步](https://docs.python.org/zh-cn/3/library/asyncio-task.html)　·　[内置函数](https://docs.python.org/zh-cn/3/library/functions.html)　·　[SQLite](https://docs.python.org/zh-cn/3/library/sqlite3.html)　·　[JSON](https://docs.python.org/zh-cn/3/library/json.html)　·　[路径](https://docs.python.org/zh-cn/3/library/pathlib.html)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `=` | 把右边算出的结果交给左边 | `qty = qty + 1` | 原先有 2 时，先算出 3，再用 qty 指向 3。右边若引用尚未定义的名字会报错。 |
| `' ' 与 " "` | 包住一段文字 | `book_id = "017"` | 保留开头的零。要拿它当数字计算，可先用 int(book_id) 转成整数 17。 |
| `#` | 从这里开始是给人看的说明 | `n = 2  # 张数` | 注释到本行结束。写在引号内的井号仍然是字符串的一部分。 |
| `print` | 把值送到输出位置 | `print("总价", 30 * 2)` | 先算乘法，默认用空格隔开两项，看到「总价 60」，然后换行。 |
| `+ - * /` | 加、减、乘、除 | `7 / 2` | 结果是 3.5。加号用在两个字符串之间时把它们连接，不能直接把数字与字符串相加。 |
| `// 与 %` | 向下取整的除法和余数 | `7 // 3, 7 % 3` | 七本书每箱装三本，装满 2 箱还余 1 本。这行一起算出两个整数。 |
| `+=` | 根据旧值更新 | `total += 3` | 对这里的整数，等同于把 total 取出来加 3 再写回。第一次使用前要先给初值。 |
| `== 与 !=` | 比较值是否相等或不等 | `"2" == 2` | 文字与整数不相等，得到 False。!= 的结果正好相反。 |
| `< 与 >=` | 比较并得到真假 | `0 < n <= 3` | n 大于 0，且不超过 3 时才为真。n 为 3 能通过。 |
| `True / False` | 逻辑判断的真和假 | `paid = False` | 首字母大写，不加引号。文字 "False" 是非空字符串，用在 if 中反而被当作真。 |
| `None 与 is` | 没有具体的值，或判断是否同一对象 | `book is None` | 判断 book 是否就是 None。判断两个普通数字的值是否相等用 ==。 |
| `and / or / not` | 同时满足、满足任一、取反 | `qty > 0 and qty <= 3` | 左边不成立时不再算右边。and 和 or 也可以返回实际的操作数。 |
| `if / elif / else` | 选一条满足条件的路径 | `if n > 3:` | 当 n 大于 3 时执行接下来缩进的内容。elif 继续检查另一种情况，else 处理都没选中的情况。 |
| `: 与缩进` | 标出语句块开始与范围 | `if ready: run()` | 只有一条短语句可放同行。换行后，属于同一层的一组动作向右缩进相同宽度，通常用四个空格。 |
| `[ ]` | 按顺序存多项或按下标取一项 | `["海", "山"][0]` | 先建一份列表，再从位置 0 取出「海」。位置 -1 是最后一项。越过有效下标会报错。 |
| `切片` | 按范围取一段 | `[10, 20, 30][1:3]` | 从位置 1 开始，到位置 3 之前为止，得到 [20, 30]。结束位置不包含在结果里。 |
| `{键: 值}` | 建立按键查值的字典 | `book = {"id": 17, "title": "海"}` | book["title"] 会取到「海」。直接读取不存在的键会抛出 KeyError。 |
| `.get` | 按键读字典，缺失时有备用值 | `counts.get("海", 0)` | 找不到这个键就返回 0。这句自身不会把键加进字典。 |
| `.items()` | 取出字典里的键和值 | `for name, count in counts.items():` | 每轮先拿到一个键值对，再分别给 name 和 count。下一行写如何用它们。 |
| `( ) 与元组` | 调用函数、分组或组织一组位置固定的值 | `pair = (17, "海")` | 逗号把两项组成元组。单项元组写 (17,)，只写 (17) 还是一个数字。 |
| `a, b = ...` | 按次序拆给多个名字 | `code, title = (17, "海")` | code 收到 17，title 收到「海」。普通拆包要求左右数量相同。 |
| `len` | 数容器里有多少项 | `len(["海", "海"])` | 相同内容在列表里占两个位置，得到 2。对字典调用得到键的数量。 |
| `append` | 给原列表末尾加一项 | `books.append("山")` | 原列表变长。这一步返回 None，把它赋给 books 反而会失去原来的列表引用。 |
| `in 与 not in` | 判断是否包含 | `"id" in book` | 若 book 是字典就检查有没有这个键。在 for 语句里，in 用来引出将被逐项读取的对象。 |
| `for / range` | 多次执行同一段动作 | `for i in range(3):` | i 依次拿到 0、1、2，分别执行一次缩进的内容，终点 3 不包含在内。 |
| `while / break` | 只要条件成立就重复，可以提前退出 | `while qty > 0:` | 每轮开始先判断。循环内应有让条件发生变化或主动 break 的机会，否则可能一直运行。 |
| `列表推导式` | 把逐项计算的结果收成一份列表 | `[x * 2 for x in [1, 2, 3] if x > 1]` | 先让 x 逐项取值，保留 2 与 3，再乘 2，得到 [4, 6]。 |
| `def` | 定义可以反复调用的函数 | `def total(price, qty=1):` | 括号里是参数。调用 total(30) 时 price 取 30，第二个没传，qty 就用 1。下一行缩进写动作。 |
| `return` | 把函数结果送回调用处 | `return price * qty` | 假定单价 30、数量 2，调用处会得到 60。若只有 print，函数走到末尾通常返回 None。 |
| `lambda` | 临时写一个由单个表达式组成的函数 | `sorted([3, -5, 1], key=lambda n: abs(n))` | 传给排序函数计算比较依据。按绝对值从小到大，结果为 [1, 3, -5]。 |
| `* 与 **` | 按位置或按名字收集和传递参数 | `total(**{"price": 30, "qty": 2})` | 把字典拆成两项命名参数。单星号可以把列表按位置拆开。数学式中的双星号是乘方。 |
| `f"..."` | 把表达式结果嵌入字符串 | `f"应付 {30 * 2} 元"` | 引号前的 f 让花括号中的表达式被计算，得到文字「应付 60 元」。 |
| `.` | 从一个对象取出属性或方法 | `"海,2".split(",")` | 从字符串上取出 split 方法，再用括号调用，按英文逗号拆成两段文字。 |
| `import / from` | 使用另一个模块给出的功能 | `from pathlib import Path` | 从 pathlib 模块引入 Path。之后可以直接写 Path("books.txt") 表示相对路径。 |
| `with / as` | 进入和离开一段需要收尾的操作 | `with open("books.txt", encoding="utf-8") as f:` | 打开文本文件，把文件对象取名 f。离开缩进块时自动关闭文件，发生异常也会尝试收尾。 |
| `try / except` | 尝试操作并有选择地处理异常 | `except ValueError as err:` | 放在 try 语句块后。若里面的操作抛出 ValueError，就把异常对象取名 err，执行这一支。 |
| `class / self` | 规定一类对象的属性和动作 | `self.title = title` | 在普通实例方法里，self 代表现在操作的这个对象。右边是传进来的值，左边是保存它的位置。 |
| `@` | 装饰器，在定义时处理下方的函数或类 | `@app.get("/books")` | 例如 Flask 用它登记一条路由。服务收到匹配的请求时再调用下方函数。 |
| `: 类型 与 ->` | 给参数、变量或返回值写类型提示 | `def double(n: int) -> int:` | 希望传入整数并返回整数。Python 自身通常不会仅凭这行拒绝别的类型。 |
| `__name__` | 区分直接启动和被其他文件导入 | `if __name__ == "__main__":` | 直接把这个文件当脚本运行时，才执行该条件下缩进的入口代码。 |
| `assert` | 让程序检查一个预期 | `assert total(30, 2) == 60` | 在正常测试模式下，条件为假就抛出 AssertionError。优化模式能移除断言，因此业务校验另写判断。 |
| `async / await` | 定义协程并在需要处等待结果 | `result = await read_book(17)` | 在协程中等待可等待对象完成，再让 result 指向结果。等待期间事件循环可以处理别的工作。 |
| `int、float、str` | 把值转成整数、浮点数或文字 | `int("17") + 1` | 先把字符串读成整数 17，再加 1。若传入 "海"，转换会抛出 ValueError。 |
| `isinstance` | 检查一个值是否属于给定类型或其子类 | `isinstance("2", int)` | 这是文字，结果为 False。Python 中布尔类型是 int 的子类，严格校验数量时也要考虑。 |
| `sorted` | 按要求排序，返回一个新列表 | `sorted([20, 5, 11])` | 得到 [5, 11, 20]。原来的列表没有被原地重排。 |
| `set` | 集合，用来去重或检查是否存在 | `len(set([17, 17, 23]))` | 同一个值 17 只保留一次，集合里共有两项。不要依赖集合的显示顺序。 |
| `Path` | 用一个对象表示文件路径 | `Path("books.txt").read_text(encoding="utf-8")` | 从工作目录找到 books.txt，按 UTF-8 读取全部文字。文件不存在会抛出异常。 |
| `json.loads 与 json.dumps` | 在 JSON 文本与 Python 值之间转换 | `json.loads('{"stock":0}')["stock"]` | 解析后得到字典，再读 stock 得 0。没有结尾 s 的 load 和 dump 与文件对象配合。 |
| `urlopen` | 通过 Python 发出请求并读取响应 | `with urlopen(url, timeout=3) as r:` | 后面的缩进块里可以用 r.read() 读字节。需要先导入函数并准备好 URL，失败时需处理异常。 |
| `sqlite3.connect` | 打开一个 SQLite 数据库连接 | `db = sqlite3.connect(":memory:")` | 这里用内存中的临时数据库，关闭这次普通内存连接后数据消失。给出文件路径则可保存在磁盘。 |
| `execute 与 fetchone` | 先执行语句，再从结果取一行或多行 | `db.execute("SELECT 17").fetchone()` | 默认返回只有一项的元组 (17,)。没取到行通常返回 None，要与查到一行空值区分。 |
| `commit 与 rollback` | 提交或撤销正在进行的数据库事务 | `db.rollback()` | 撤销这次尚未提交的修改，能否生效取决于当前事务状态。先前已提交的事务不会被这句一起撤销。 |

<a id="syntax-sql"></a>

## SQL 查询与写入

[从一段完整代码学起](sql.md)　·　[参考文档](https://www.postgresql.org/docs/current/tutorial-sql.html)　·　[SELECT](https://www.postgresql.org/docs/current/sql-select.html)　·　[事务](https://www.postgresql.org/docs/current/tutorial-transactions.html)　·　[聚合](https://www.postgresql.org/docs/current/functions-aggregate.html)　·　[SQLite 参数](https://docs.python.org/zh-cn/3/library/sqlite3.html)　·　[条件表达式](https://www.postgresql.org/docs/current/functions-conditional.html)　·　[字符类型](https://www.postgresql.org/docs/current/datatype-character.html)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `表名与列名` | 表存放许多行，列给每项数据取名 | `SELECT title FROM books;` | 从 books 表读出每一行的 title 列。语句中关键词大写是常见习惯。 |
| `;` | 标出一条 SQL 语句结束 | `SELECT 2 + 3;` | 支持直接计算的数据库返回一行一个值 5。程序驱动有时要求一次只传一条语句。 |
| `CREATE TABLE` | 新建表并定义列 | `CREATE TABLE books (id INTEGER, title TEXT);` | 这张表有 id 和 title 两列，还没有任何行。在 SQLite 里 INTEGER 和 TEXT 指定列的类型倾向。 |
| `PRIMARY KEY` | 让一列或几列唯一标识一行 | `id INTEGER PRIMARY KEY` | 在这张书表里，用 id 就能定位一本书。两本不同的书不能共用同一个 id。 |
| `NOT NULL 与 UNIQUE` | 给写入值加限制 | `code TEXT NOT NULL UNIQUE` | 必须提供非空值，并且不能重复。空字符串仍然是字符串，要禁止它还需其他检查。 |
| `REFERENCES` | 把本表中的值和另一张表关联 | `book_id INTEGER REFERENCES books(id)` | 在外键检查开启时，非空书号必须有对应的书，能阻止指向不存在书号的记录。 |
| `CHECK` | 限制一行中允许的情况 | `stock INTEGER NOT NULL CHECK (stock >= 0)` | 非空且不能是负数。把库存写成 -1 会违反检查条件。 |
| `INSERT INTO` | 新增一行或多行 | `INSERT INTO books(id, title) VALUES (1, '海');` | 列的次序和值一一对应，1 放进 id，文字放进 title。SQL 字符串通常用单引号。 |
| `SELECT / FROM` | 选哪些列，从哪里读 | `SELECT id, title FROM books;` | 先看 FROM 找表，再看 SELECT 列出了哪些结果列。实际执行顺序由数据库安排。 |
| `*` | 选全部列或统计全部行 | `SELECT * FROM books;` | 这里展开为表的各列。COUNT(*) 里的星号表示数符合条件的行，两处读法不同。 |
| `WHERE 与 =` | 保留条件为真的行 | `SELECT title FROM books WHERE id = 1;` | 逐行理解时只保留编号等于 1 的书。条件中的单等号在比较两边的值。 |
| `NULL 与 IS NULL` | 用专门的判断查空值 | `SELECT id FROM books WHERE title IS NULL;` | NULL 表示缺少值。写 title = NULL 通常得到未知，WHERE 不会把它当作真。 |
| `AS 与 .` | 给表或列起一个短名字 | `SELECT b.title AS name FROM books AS b;` | b 代表本次查询中的 books，点号说明取它的 title。结果中的列显示为 name，原表没被改名。 |
| `JOIN / ON` | 按条件配对两边的行 | `SELECT b.title, l.qty FROM books b JOIN loans l ON b.id = l.book_id;` | 一本书匹配两笔借阅就产生两行，完全没匹配上的书不会出现在普通内连接结果里。 |
| `LEFT JOIN` | 保留左侧没有匹配项的行 | `FROM books b LEFT JOIN loans l ON l.book_id = b.id` | 没借过的书也有一行，右侧列补 NULL。统计借阅笔数时可数 l.id 的非空值。 |
| `GROUP BY` | 先按相同的键分组，再分别计算 | `SELECT book_id, SUM(qty) FROM loans GROUP BY book_id;` | 同一书号的 2 本和 1 本放在一组，借出总数为 3，其他书号另算。 |
| `COUNT / SUM / AVG` | 数行、求和、求平均等聚合操作 | `SELECT COUNT(*), SUM(qty) FROM loans;` | 借了两笔，分别 2 本和 1 本，得到 2 和 3。没有行时 COUNT 为 0，SUM 通常为 NULL。 |
| `HAVING` | 对已经形成的组做筛选 | `GROUP BY book_id HAVING SUM(qty) >= 3` | 只保留合计至少三本的书号组。WHERE 在分组之前选择原始行。 |
| `ORDER BY 与 LIMIT` | 规定结果顺序和最多取几行 | `ORDER BY stock DESC, id ASC LIMIT 2` | 按库存从多到少，同库存按编号从小到大，取前两行。没有排序时无法依赖固定次序。 |
| `UPDATE / SET` | 给选中的行写新值 | `UPDATE books SET stock = stock - 1 WHERE id = 1 AND stock > 0;` | 只更新 1 号且尚有库存的记录。检查改动行数，没选中任何行就没有成功借出。 |
| `DELETE FROM` | 删除符合条件的行 | `DELETE FROM books WHERE id = 99;` | 只在临时练习表中试。先用同一个 WHERE 查询核对范围，省略条件会让整表的行进入删除范围。 |
| `BEGIN / COMMIT / ROLLBACK` | 把一组操作放进事务 | `BEGIN; UPDATE books SET stock = 5 WHERE id = 1; ROLLBACK;` | 这一组以撤销结束，普通事务表里的修改不保留。想让成功的更新生效就以 COMMIT 提交。 |
| `? 与 $1` | 使用驱动或数据库约定的参数位置 | `db.execute("SELECT title FROM books WHERE id = ?", (17,))` | 这是 Python 的 SQLite 写法。SQL 文本和参数分开传，驱动按位置绑定。其他驱动的符号可能不同。 |
| `COALESCE` | 从左到右选第一个非 NULL 的值 | `COALESCE(SUM(qty), 0)` | 当一个组没有可加的数量时，SUM 可能给出 NULL。报表确认可按零展示时，再用 0 兜底。 |
| `VARCHAR(n)` | 在支持此规则的数据库中声明长度有上限的文字列 | `title VARCHAR(80)` | 在 PostgreSQL 里这里按字符限制长度。换用 SQLite 等系统，要另查是否真正执行这项长度限制。 |

<a id="syntax-json"></a>

## JSON 数据

[从一段完整代码学起](network.md)　·　[参考文档](https://www.rfc-editor.org/rfc/rfc8259.html)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `{ }` | 用对象存放多项有名字的数据 | `{"id":17,"title":"海"}` | 一项叫 id，一项叫 title。读取时应该按名字找，不依赖字段顺序。 |
| `"名字": 值` | 冒号分开字段名和值 | `{"code":"017"}` | 冒号左边是双引号包住的字段名，右边是一个字符串。单引号、裸名字不符合标准 JSON 写法。 |
| `[ ]` | 有顺序的数组 | `[{"id":17},{"id":23}]` | 前后两项都是对象。在 JavaScript 或 Python 中解析后，取位置 0 得到第一项。 |
| `,` | 分开相邻的成员 | `["海","山"]` | 两项之间只有一个逗号，最后一项后面不能再留逗号。标准 JSON 也不支持行注释。 |
| `number 与 string` | 数字和数字外观的文字要分开 | `{"id":"17","qty":2}` | 书号当文字，数量当数字。两者在程序中拿来比较、相加时结果可能不同。 |
| `true / false / null` | 布尔值与空值 | `{"paid":false,"due":null}` | paid 明确为假，due 字段存在但值为空。缺少 due 字段又是另一种情况。 |
| `\ 与 \"` | 在字符串中表示特殊字符 | `{"msg":"他说\"好\"\n"}` | 反斜杠让双引号成为正文的一部分。末尾的反斜杠加 n 解析后代表换行。 |

<a id="syntax-net"></a>

## URL 与 HTTP 报文

[从一段完整代码学起](network.md)　·　[参考文档](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages)　·　[URL](https://developer.mozilla.org/en-US/docs/Web/URI/Reference)　·　[状态码](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `://` | 这里把协议名和主机部分隔开 | `https://example.org/books` | https 表示按 HTTPS 通信，example.org 是目标主机名，/books 是请求路径。 |
| `:端口` | 主机上接收连接的编号 | `http://127.0.0.1:8000/` | 到本机的 8000 端口。上面需要有一个正在运行并监听该端口的服务。 |
| `/` | 路径中的层次 | `/books/17` | 整个路径交给服务处理，服务可以约定最后的 17 表示书号。它未必对应磁盘目录。 |
| `? 与 &` | 查询字符串的开头与常用分隔符 | `/books?q=web&page=2` | 问号后传了两个参数。按常见表单约定，q 的值是 web，page 的值是 2。 |
| `%xx` | 把某个字节写成百分号和两位十六进制 | `?q=web%20api` | 这里 %20 解码后是空格。一个汉字用 UTF-8 编码后通常要写多组三个字符。 |
| `# 片段` | 指向资源内部的位置 | `/guide#intro` | 浏览器可在拿到文档后定位到 intro。这个片段不会随 HTTP 请求目标发给服务器。 |
| `GET / POST` | 请求方法 | `GET /books/17 HTTP/1.1` | 方法、请求目标、协议版本用空格分开。GET 请求读取表示，POST 把数据交给目标按约定处理。 |
| `HTTP/1.1` | 说明通信所遵循的版本 | `HTTP/1.1 200 OK` | 这是 HTTP/1.1 响应的第一行。HTTP/2 在线上传输的格式不同，工具也能把它展示成人能读的字段。 |
| `Host` | 说明要访问哪个主机 | `Host: example.org` | 同一台机器上可能接了多个网站。服务可结合此信息选择如何处理。 |
| `字段名: 值` | HTTP 的头字段 | `Content-Type: application/json` | 说明这次携带的内容应按 JSON 解释。Accept 则用来表达希望收到的媒体类型。 |
| `空行` | 在 HTTP/1.1 中标明头字段结束 | `Content-Length: 2` | 头字段之后还有一个空行，才可能开始正文。这里长度按字节计，两个英文字符和两个汉字通常不同。 |
| `2xx / 4xx / 5xx` | 状态码的首位表示类别 | `HTTP/1.1 404 Not Found` | 2 开头表示成功，4 开头表示客户端错误类，5 开头表示服务端错误类。失败原因还要结合路径和响应正文查。 |
| `ETag 与 If-None-Match` | 用服务给出的标签核对表示的版本 | `If-None-Match: "v1"` | 例如再读同一资源时带上原标签，若仍匹配，服务可能回 304 让客户端复用本地正文。更新时的 If-Match 则要求当前标签匹配指定条件。 |

<a id="syntax-shell"></a>

## 终端、Bash 与 PowerShell

[从一段完整代码学起](terminal.md)　·　[参考文档](https://www.gnu.org/software/bash/manual/bash.html)　·　[PowerShell 引号](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_quoting_rules)　·　[管道](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_pipelines)　·　[环境变量](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_environment_variables)　·　[npm](https://docs.npmjs.com/cli/v11/commands/npm-run/)　·　[Python 选项](https://docs.python.org/zh-cn/3/using/cmdline.html)　·　[curl](https://curl.se/docs/tutorial.html)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `命令 参数` | 先找程序，再看传给它什么 | `python check.py` | 让 Python 读取当前目录下的 check.py。脚本已在其他位置时要给正确路径。 |
| `- 与 --` | 许多命令用它们引出选项 | `node --version` | 询问安装的 Node.js 版本。同一字母在不同程序里可能有不同含义，用对应命令的帮助核实。 |
| `. 与 ..` | 当前目录和上一级目录 | `cd ../practice` | 在 Bash 中先从当前目录找上一级，再进入其中的 practice。不会创建缺少的目录。 |
| `./ 与 .\` | 显式从当前目录查找路径 | `.\.venv\Scripts\python.exe check.py` | 这是 Windows PowerShell 的例子。从当前文件夹里的虚拟环境启动 Python，运行 check.py。 |
| `/ 与 \` | 文件路径中的层次 | `practice/01-demo/index.html` | 先进入 practice，再进入 01-demo，最后找到文件。Windows 常用反斜杠，网页地址使用正斜杠。 |
| `" "` | 把含空格的内容当作一个参数 | `cd "my demo"` | 在 Bash 里目录名有空格也可以一次交给 cd。双引号内仍可展开变量。 |
| `' '` | 尽量按原样传文字 | `printf '%s\n' '$HOME'` | Bash 的单引号让第二个参数保留美元符号，屏幕看到 $HOME。改成双引号就会展开目录值。 |
| `#` | 脚本中的注释 | `pwd  # 看当前目录` | 在 Bash 脚本中，这里的井号及后面文字不会交给 pwd。当成路径或网址的一部分时要认清引号位置。 |
| `NAME=value` | Bash 中设变量或给一次命令提供环境 | `PORT=8000 node app.js` | 这次运行的 Node 进程能读到 PORT。Bash 此处等号两侧不加空格，PowerShell 写法不同。 |
| `$ 与 ${ }` | Bash 展开变量值 | `printf '%s\n' "${name}.txt"` | 如果 name 的值为 book，输出 book.txt。花括号分清变量名到哪里结束。 |
| `$( )` | Bash 把一条命令的输出放在这里 | `here="$(pwd)"` | 先运行 pwd，去掉末尾换行，再把输出保存到 here。使用它时写 "$here"。 |
| `\|` | 管道，把输出交给下一条命令 | `printf 'a\nb\n' \| wc -l` | Bash 中右侧统计收到的换行，得到 2。PowerShell 在自己的命令之间还可传对象。 |
| `> 与 >>` | 把输出写进文件 | `printf 'ok\n' >> demo.log` | 两个大于号会追加。单个大于号可能清空已有文件，只对自己准备的练习文件使用。 |
| `&& 与 \|\|` | Bash 依照前一条命令的成败决定下一条 | `cd demo && pwd` | 进入目录成功才显示路径。双竖线相反，前一条失败才运行后面的命令。 |
| `\ 换行` | Bash 用行末反斜杠续写同一命令 | `curl -i \` | 下一行接网址。反斜杠必须紧挨换行，后面多一个空格可能改变结果。PowerShell 的续行语法不同。 |
| `$?` | Bash 中看上一条命令的退出状态 | `printf '%s\n' "$?"` | 通常 0 表示成功，非零含义查该命令。PowerShell 的 $? 给出成功与否，原生程序的数值退出码看 $LASTEXITCODE。 |
| `Get- / Set-` | PowerShell 命令名常用动词加名词 | `Get-ChildItem -Name` | Get 表示读取，ChildItem 是里面的项目，-Name 让它只列名字。 |
| `-LiteralPath` | PowerShell 按给定文字解释路径 | `Set-Location -LiteralPath ".\practice"` | 把当前位置设为 practice。文件夹名即使含有方括号也按实际字符理解。 |
| `$env:` | 读写 PowerShell 当前进程的环境变量 | `$env:PORT = "8000"` | 之后从这个窗口启动的子程序通常也会收到该值。关闭窗口不会把本例设置永久留给后续窗口。 |
| `&` | PowerShell 按指定路径调用程序 | `& ".\.venv\Scripts\python.exe" --version` | 双引号里的路径是字符串，前面的 & 让 PowerShell 执行它。命令的参数另写在后面。 |
| `npm install` | 根据包名或项目清单准备依赖 | `npm install` | 在含 package.json 的练习目录运行，通常要联网。npm ci 则要求相符的锁文件，并会重建依赖目录。 |
| `npm run` | 执行项目自己定义的脚本 | `npm run build` | 先到 package.json 的 scripts 里找 build，再执行对应命令。不同项目的 build 可能完全不同。 |
| `python -m` | 让当前 Python 运行指定模块 | `python -m pip --version` | 检查这个 Python 使用的包安装工具及其位置。虚拟环境里要核对是否选中了目标解释器。 |
| `curl -i 与 -H` | 向地址请求资源并观察 HTTP 结果 | `curl -i http://127.0.0.1:8000/books` | 服务已启动时，-i 把响应头和正文一起显示。-H 后面可加一条请求头。在旧版 Windows PowerShell 可明确调用 curl.exe。 |

<a id="syntax-config"></a>

## 配置文件与环境变量

[从一段完整代码学起](config.md)　·　[参考文档](https://yaml.org/spec/1.2.2/)　·　[Terraform](https://developer.hashicorp.com/terraform/language/syntax/configuration)　·　[XML](https://www.w3.org/TR/xml/)　·　[NGINX](https://nginx.org/en/docs/beginners_guide.html)　·　[Dockerfile](https://docs.docker.com/reference/dockerfile/)　·　[Kubernetes](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)　·　[Spring Boot](https://docs.spring.io/spring-boot/reference/features/external-config.html)

| 名字或写法 | 含义 | 看个例子 | 怎样读 |
| --- | --- | --- | --- |
| `键: 值` | YAML 中给一个设置取名 | `replicas: 2` | 冒号后留空格，这里的值是整数 2，具体控制什么由读取它的程序决定。 |
| `缩进` | YAML 用前导空格划分层级 | `  port: 8000` | 前面多出的空格表示它属于上一层。并排项目左边对齐，缩进不要用制表符。 |
| `-` | YAML 列表中一项的开始 | `- name: web` | 短横线后是一项对象，它有名为 name 的属性。下一项用同样缩进的短横线引出。 |
| `" " 与 ' '` | 明确把值当成文字 | `version: "01"` | 这里需要保留两位外观，用引号避免读取时被当成数。双引号还支持特定转义。 |
| `\| 与 >` | YAML 的多行字符串 | `run: \|` | 后面缩进的多行通常保留内部换行。用 > 则通常把相邻的普通文本行折成一行。 |
| `#` | 在设置旁写注释 | `port: 8000  # 本机演示` | YAML、TOML 支持这种说明，标准 JSON 不支持。引号内的井号可以是文字。 |
| `键 = 值` | TOML、属性文件或 HCL 常见的赋值形式 | `port = 8000` | 具体规则看扩展名。TOML 能区分整数和字符串，Java 属性文件通常读出字符串。 |
| `${...}` | 引用配置或进行插值的一种写法 | `server.port=${PORT:8080}` | 在 Spring Boot 的属性文件里，先找 PORT，找不到用 8080。相同符号在不同工具中的默认值写法可能不同。 |
| `<元素>` | XML 用首尾标签包住内容 | `<version>1.0</version>` | 开头和结尾的名字要一致。嵌套时，后打开的元素先关闭。 |
| `{ } 与 ;` | NGINX 配置里的块与指令 | `location /books { proxy_pass http://127.0.0.1:8000; }` | 花括号限定这组配置的范围，分号结束转发指令。这一块要放在恰当的 server 中。 |
| `FROM / COPY / CMD` | 镜像配方中的指令 | `CMD ["node", "app.js"]` | FROM 选基础镜像，COPY 复制文件。示例 CMD 给出容器启动时默认运行的程序和参数，启动时可以覆盖。 |
| `apiVersion / kind / spec` | Kubernetes 资源的版本、种类和期望状态 | `kind: Deployment` | 这是一个部署对象的种类。名字放在 metadata，想运行多少份等目标写在 spec，控制器再尝试满足它。 |
| `var. 与 &&` | Terraform 读取输入变量，并组合验证条件 | `var.copies >= 1 && var.copies <= 5` | 先读取输入的副本数，再要求两侧条件同时成立。若还要整数，可再比较 floor(var.copies) 与原值。 |
