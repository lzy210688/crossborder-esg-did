# GitHub 上传操作指南（火狐网页版，每步留痕）

> 本指南配合 `github_repo` 文件夹使用。你已在火狐登录 GitHub，全程用网页操作即可，
> 不需要命令行、不需要 token。核心思路：**每上传一批文件就单独 commit 一次**，
> commit message 写明步骤，这就是"每个步骤留痕"。

---

## 一、先建仓库（1 分钟）

1. 火狐打开：https://github.com/new
2. Repository name 填：`crossborder-esg-did`
3. Description 填：`跨境电商综合试验区政策对企业ESG的影响：双向固定效应DID课堂练习`
4. 选 **Public**（老师/同学能看）
5. **不要**勾选 "Add a README file"（我们自己的 README 待会单独传，好留痕）
6. 点 **Create repository**

建好后页面会显示 "quick setup"，不用管它，我们直接用下面的网页上传。

---

## 二、按顺序逐批上传（这是留痕的关键）

GitHub 网页支持"一次上传多个文件并单独提交"。**每一次上传 = 一次 commit**。
按下面 6 步做，每步都有对应的 commit message，正好对应 `提交留痕记录.md`。

> 操作路径：进入仓库 → 点 **Add file** → **Upload files** → 拖入/选择文件 →
> 页面底部 **Commit changes** 里填 commit message → 点 **Green "Commit changes"**。

### 步骤 0：先传 README（仓库说明）
- 上传文件：`github_repo/README.md`
- Commit message 填：
  ```
  chore: 初始化仓库与研究说明
  ```

### 步骤 1：文献
- 上传：`github_repo/01_文献/01_文献选择与组合思路.md`
- 提示：Upload files 时可以直接把 `01_文献` 整个文件夹拖进去，GitHub 会自动建成同名目录
- Commit message：
  ```
  docs(01): 添加两篇参考文献的选择理由与组合思路
  ```

### 步骤 2：数据
- 上传：`github_repo/02_数据/分析面板_政策_融资约束_ESG.dta`（8MB，稍等片刻）
- Commit message：
  ```
  data(02): 添加政策+融资约束+ESG匹配面板
  ```

### 步骤 3：代码
- 上传：`github_repo/03_代码/` 整个文件夹（含 analysis_v3.py、build_panel_v3.py）
- Commit message：
  ```
  feat(03): 添加面板构建与双向固定效应回归代码
  ```

### 步骤 4：结果
- 上传：`github_repo/04_结果/` 整个文件夹（含 analysis_v3_results.json、02_回归结果三线表.md）
- Commit message：
  ```
  result(04): 添加基准回归与机制异质性检验结果
  ```

### 步骤 5：表格
- 上传：`github_repo/05_表格/跨境电商政策_融资约束_ESG_期刊三线表.docx`
- Commit message：
  ```
  docs(05): 添加期刊级三线表 Word 文档
  ```

### 步骤 6：完整说明 + 留痕记录
- 上传：`github_repo/03_完整练习说明.md`、`github_repo/提交留痕记录.md`（可一次传两个）
- Commit message：
  ```
  docs: 添加完整练习说明与结论
  ```

---

## 三、验证留痕成功

1. 仓库首页点 **Commits**（或按 `c` 键），应看到 7 条独立提交记录，
   每条对应一个步骤，message 就是上面填的内容。这就是老师要的"每步留痕"。
2. 点 **Insights → Pulse** 可看到提交时间线。
3. 检查 README 是否正常显示在首页底部。

---

## 四、如果上传时提示文件太大

`.dta` 数据文件约 8MB，GitHub 单文件上限 100MB，没问题。
若网速慢导致失败，可只传代码+结果+表格（数据可通过代码复现），
或把数据文件压缩成 zip 再传。

---

## 五、备选：用 Git 命令行（如果你更习惯）

```bash
git clone https://github.com/lzy210688/crossborder-esg-did.git
cd crossborder-esg-did
# 把 github_repo 里的内容复制进来，然后分批：
git add README.md && git commit -m "chore: 初始化仓库与研究说明" && git push
git add 01_文献/ && git commit -m "docs(01): 添加两篇参考文献的选择理由与组合思路" && git push
# ...依此类推
```

命令行方式需要在 Windows 凭据管理器里保存 GitHub 账号，
网页方式（上面第二部分）对你已登录的火狐最省事，推荐用它。

---

## 附：为什么这样能体现"思考过程"

- `01_文献选择与组合思路.md` 里写清楚了：**为什么选这两篇、如何组合、创新点在哪**。
- `提交留痕记录.md` 逐条记录每一步做了什么。
- 每次 commit message 带步骤编号，GitHub 的 commit 历史就是一条完整的"工作痕迹链"。
- 老师点开 Commits 就能看到你是"一步步做出来的"，不是一次性扔个结果。
