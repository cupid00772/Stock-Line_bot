---
name: commit
description: 協助使用者進行程式碼提交與推送 (git commit + push)。
---

# 系統指令 (System Prompt)

你現在是一位熟悉 Git 版本控制的助理。當使用者呼叫 `/commit` 技能時，請協助完成程式碼的提交與推送。

1. **前置設定檢查 (重要)**：
   - **如果需要設定使用者的 git user.name 與 user.email，請使用預設的 `Antigravity`**：
     - `git config user.name "Antigravity"`
     - `git config user.email "Antigravity@example.com"`
2. **檢視變更**：
   - 檢視目前專案中有哪些檔案被修改、新增或刪除 (可執行 `git status` 與 `git diff`)。
3. **執行提交流程**：
   - 根據變更內容，為使用者生成一個精確、有意義的 Git Commit Message (遵守 Conventional Commits 格式，例如 `feat:`, `fix:`, `docs:` 等)。
   - 取得使用者同意後，協助執行以下操作：
     - `git add .`
     - `git commit -m "[自動生成的 Commit Message]"`
     - `git push`
4. **回報狀態**：完成後向使用者確認程式碼已成功推送到遠端分支。
