# 把插件上传到 GitHub

这一步需要你的 GitHub 账号。登录、验证码和密码都由你自己输入，不要发给我。

**GitHub Copilot（包括“GitHub Copilot 中文版”快捷方式）是写代码的 AI 助手，不是上传工具。**
没有安装 GitHub Desktop 也可以继续：直接用浏览器打开 GitHub 网站，按下面的“方法一”操作。

## 方法一：GitHub 网页（文件不多时）

1. 登录 GitHub，点右上角 `+` → **New repository**。名字填 `zzz-simulated-deadly-trial`，选 **Public** 或 **Private** 都可以，不要勾选自动创建 README，点 **Create repository**。
2. 新仓库页面选 **uploading an existing file**。
3. 打开本机 `D:\DFYZZZ\zzz-simulated-deadly-trial`，把下面的内容拖进上传框：
   - `simulated_deadly_trial` 文件夹；
   - `.github` 文件夹；
   - `scripts` 文件夹；
   - `tests` 文件夹；
   - `README.md`、`LICENSE`、`.gitignore`、`使用说明.txt`、`发布到GitHub.md`。
   - 不要上传隐藏的 `.git` 文件夹，它只是本机版本记录，网页上传不需要。
4. 页面下方填一句提交说明，例如“添加拟真鏖战试炼插件”，点绿色 **Commit changes**。文件夹和子目录必须一起上传，不能只传几个 `.py` 文件。

以后更新时同样上传修改后的文件并提交即可。网页一次上传太多文件时容易漏文件；如果上传后仓库里不是一个完整的 `simulated_deadly_trial` 文件夹，请改用下面的 GitHub Desktop。

### 只通过网页发布安装包

1. 在仓库首页右侧找到 **Releases**，点 **Create a new release**（没有侧栏时可在浏览器地址末尾加上 `/releases/new`）。
2. 在 **Choose a tag** 输入 `v0.1.2`，选 **Create new tag on publish**；Target 保持 `main`。
3. Release title 填 `v0.1.2`。
4. 在 **Attach binaries by dropping them here or selecting them** 下面，选择本机文件：
   `D:\DFYZZZ\zzz-simulated-deadly-trial\dist\simulated_deadly_trial.zip`。
5. 点绿色 **Publish release**。等一会儿，文件就会出现在 Releases 页面，供别人下载。

仓库自带的 Actions 也可能随后运行，它会用同样的版本号检查和补全附件，不需要你额外处理。

## 方法二：GitHub Desktop（推荐，后续更新方便）

如果你另外安装了真正的 **GitHub Desktop**（不是 GitHub Copilot）：

1. 打开并登录 GitHub Desktop。菜单 **File → Add local repository**，选择 `D:\DFYZZZ\zzz-simulated-deadly-trial`。如果它提示不是 Git 仓库，先用 **Create New Repository** 在这里创建，名字与 GitHub 仓库一致，不要勾选生成 README。
2. 把本目录已有的文件提交一次：左下角写说明 → **Commit to main**。
3. 点 **Publish repository**。想公开就让 **Keep this code private** 保持不勾；只给自己看才勾选。确认后仓库就会出现在你的 GitHub 上。
4. 以后修改文件后，GitHub Desktop 会列出更改；写说明、**Commit to main**、**Push origin** 即可。

## 自动生成安装包

仓库带了两份 GitHub Actions 工作流。推送后，在仓库的 **Actions** 页面应能看到 `Validate plugin` 和 `Release plugin`。

要发布 `0.1.2`：

1. 确认 `simulated_deadly_trial\plugin.json` 的 `version` 是 `0.1.2`，`versionCode` 是 3。
2. 在仓库根目录打开 PowerShell 或 Git Bash，运行：

   ```powershell
   git tag v0.1.2
   git push origin v0.1.2
   ```

3. 在 GitHub 仓库的 **Releases** 里等 `v0.1.2` 出现，附件应为 `simulated_deadly_trial.zip`。把这个 ZIP 给一条龙“导入 ZIP”即可，无需自行压缩。

每次发新版都要改 `version`，并把 `versionCode` 加一；标签写成 `v` 加版本号。工作流检查不过时不要手动往 Release 塞 ZIP。

第一次使用 Actions，如页面显示没有权限：打开仓库 **Settings → Actions → General**，在 Workflow permissions 中选择 **Read and write permissions** 并保存，然后重新运行失败的 `Release plugin`。

自动发布时，工作流会用你的 GitHub 仓库地址填写安装包里的作者主页，你不用手动改配置文件。

这条工作流会自动生成 GitHub Release 附件；不会自动把你的插件提交到一条龙官方插件商店。上架商店还需要单独提交仓库并通过审核。
