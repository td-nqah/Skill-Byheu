---
name: package-bh
description: "Packages the current conversation into a concise Vietnamese handover file (Package.md) to resume in a fresh chat with minimal context tokens, scans workspace bloat (scan_bloat.ps1), and enforces 5h/weekly quota-protection rules. Triggers on: đóng gói chat, nén ngữ cảnh, lưu phiên, tiết kiệm token, /package."
argument-hint: "[pack|scan|on|strict|off]"
license: MIT
---

# Package-BH (`package-bh`)

> **MANDATORY OUTPUT LANGUAGE RULE:**
> Instructions are in English to minimize input tokens, but **ALL generated `Package.md` handover files, bloat warnings, and user-facing summaries MUST be written in Vietnamese** (unless the user explicitly requests English).

---

## 1. Session Handover (`/package` or `/package pack`)

Triggered by **"đóng gói chat"**, **"nén ngữ cảnh"**, **"lưu phiên"**, `/package`, or `/package pack`:

1. **Synthesize Full Context:** Original user goal, completed tasks, created/modified files (exact paths + 1-line summary), current state & blockers, key technical decisions/conventions, verification status, and ordered next steps.
2. **Write Handover File:** Default path `Package.md` (or `HANDOVER_<YYYYMMDD_HHmm>.md`) in the current workspace (or `docs/` if present; if no workspace is open, save to `C:\Users\ADMIN\Downloads\Package.md`).
3. **Vietnamese Handover Template:**
   ```markdown
   # BÀN GIAO PHIÊN LÀM VIỆC (SESSION HANDOVER)
   > **Ngày tạo:** YYYY-MM-DD HH:mm
   > **Mục tiêu ban đầu:** [Tóm tắt ngắn gọn mục tiêu của người dùng]

   ## 1. Trạng thái hiện tại
   - **Tiến độ:** [Đã xong phần X / Đang dừng ở bước Y]
   - **Tồn đọng / Vướng mắc:** [Chi tiết nếu có, hoặc "Không có"]

   ## 2. Tệp đã tạo / chỉnh sửa
   - `path/to/file1` - [Tóm tắt thay đổi]

   ## 3. Quyết định kỹ thuật & Quy ước
   - [Quyết định hoặc quy ước đã thống nhất]

   ## 4. Bước tiếp theo
   - [ ] Bước 1: ...
   - [ ] Bước 2: ...

   ---
   ### Prompt khởi động phiên mới:
   ```text
   Đọc file Package.md để khôi phục toàn bộ ngữ cảnh và tiếp tục từ Bước ...
   ```
   ```
4. **Notify User:** Provide a clickable `file://` link to the handover file plus the copy-paste Vietnamese prompt.

---

## 2. Workspace Bloat Scanner (`/package scan`)

Run the bundled script to detect unignored heavy directories (`node_modules`, `.git`, `dist`, `build`, `target`, `vendor`, `.venv`, `bin`, `obj`) and top large files (>500KB) that burn tokens if read naively:

```powershell
powershell -ExecutionPolicy Bypass -File "C:\Users\ADMIN\.gemini\config\skills\package-bh\scripts\scan_bloat.ps1" -Path "." -Top 10
```

---

## 3. 5 Token-Conservation & Quota-Protection Principles

1. **Targeted File Reading:** Use `StartLine`/`EndLine` (50–150 lines) on files >150 lines; never read lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `Cargo.lock`), `.map`, `.min.js`, `.log`, `.db`, or binary/media files. Locate via search before reading.
2. **Terminal Output Truncation:** Cap output (`| Select-Object -First 20`, `| Select-String "pattern"`); use `git status --short`, `git log -n 5 --oneline`, `git diff --stat`; never run recursive scans without excluding build/dependency dirs; run targeted tests with `--bail`.
3. **Surgical Edits:** Prefer `edit_file` (or `apply_edits`) over full `write_file` rewrites.
4. **Subagent Model Routing:** Default to `flash_lite` (simple search/lint) or `flash` (research/simple tests); avoid `pro`/`swarm` unless explicitly needed; prefer 1–2 direct tool calls over spawning a subagent.
5. **Context Hygiene:** Follow "One Task, One Session" — proactively suggest `/package` or `/compact` after a major milestone or ~15+ turns; keep replies concise without echoing unchanged code.

---

## 4. Modes & Commands

| Mode | Behavior |
| :--- | :--- |
| **pack** (`/package`, `/package pack`) | Summarize full context, modified files, decisions, and next steps into `Package.md` in Vietnamese with a ready-to-use new-chat prompt. |
| **scan** (`/package scan`) | Run `scan_bloat.ps1` to flag heavy directories and >500KB files. |
| **standard** (default, `on`) | Enforce all 5 token-conservation principles (50–150 line reads, truncated terminal output, `edit_file`). |
| **strict** | Max 50 lines per read, no subagents, replies <=5 sentences, remind `/package` or `/compact` every 10 tool calls. |
| **off** | Disable token-conservation mode. |

---

## 5. Reference Sources & Auto-Update

- **Canonical Repo:** `https://github.com/td-nqah/Skill-Byheu/tree/main/Package-Bh`
- **Local Scripts:** `scripts/scan_bloat.ps1`
