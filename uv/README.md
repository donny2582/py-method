# uv 練習

## 目錄

- [資料結構](#資料結構)
- [安裝 uv](#安裝-uv)
- [使用步驟](#使用步驟)
- [1. 確定 Python 版本](#1-確定-python-版本)
- [2. 下載套件並填入固定版本](#2-下載套件並填入固定版本)
  - [uv add 之後，uv.lock 也會更新嗎？](#uv-add-之後uvlock-也會更新嗎)
- [3. 執行 Python](#3-執行-python)
  - [uv run 後面可以接什麼？](#uv-run-後面可以接什麼)
- [4. 設定檔分工：pyproject.toml、uv.lock、.python-version](#4-設定檔分工pyprojecttomluvlockpython-version)
  - [4-1. pyproject.toml vs uv.lock](#4-1-pyprojecttoml-vs-uvlock)
  - [4-2. 為什麼會需要 lock 檔？](#4-2-為什麼會需要-lock-檔)
  - [4-3. 那可以不要 uv.lock 嗎？](#4-3-那可以不要-uvlock-嗎)
  - [4-4. 日常操作：完整步驟](#4-4-日常操作完整步驟)
  - [4-5. pyproject.toml 有什麼作用？](#4-5-pyprojecttoml-有什麼作用)
  - [4-6. 對照另外兩種方式](#4-6-對照另外兩種方式)
- [常用指令](#常用指令)
- [練習題](#練習題)

## 資料結構

```
uv/
├── .python-version   # 指定 Python 版本（uv 會自動下載）
├── pyproject.toml    # 專案資訊、依賴套件、dev 依賴（pytest）、build 與 pytest 設定
├── uv.lock           # （第一次 uv sync 後產生）鎖定每個套件的確切版本，要進版控
├── .venv/            # （uv sync 後產生）虛擬環境，放在專案資料夾內，不要進版控
├── src/pymethod/     # 套件程式碼（結構說明見上一層 README）
├── tests/            # pytest 測試
└── README.md
```

跟 conda 不同：uv 的環境就在專案裡的 `.venv/`，一個專案一個環境。
`pyproject.toml` 一個檔案同時管「環境依賴」和「本專案套件」，`uv sync` 會自動把 pymethod 以可編輯模式裝進 `.venv`。

[↑ 回到目錄](#目錄)

## 安裝 uv

```powershell
winget install astral-sh.uv
```

裝完重開終端機，`uv --version` 確認。

[↑ 回到目錄](#目錄)

## 使用步驟

```powershell
cd uv
uv sync                      # 建立 .venv、安裝依賴與 pymethod，並產生 uv.lock
uv run python -m pymethod    # 在 .venv 裡執行，不用手動 activate；環境類型應該是 venv
uv run pymethod              # 同上，用 [project.scripts] 定義的指令
uv run python -m src.main
uv run src\main.py
uv run pytest -v             # 跑測試
```

想手動啟用環境也可以：

```powershell
.venv\Scripts\activate
python -m pymethod
pytest
deactivate
```

[↑ 回到目錄](#目錄)

## 1. 確定 Python 版本

**版本寫在哪：** 兩個地方，作用不同

| 檔案 | 內容 | 作用 |
|---|---|---|
| `.python-version` | `3.12` | 這個專案**實際要用**哪個 Python（uv 沒有的話會自動下載） |
| `pyproject.toml` | `requires-python = ">=3.12"` | 這個套件**允許**哪些 Python，`.python-version` 必須在這個範圍內 |

```powershell
uv python pin 3.12      # 改 .python-version 為 3.12（用最新的 3.12.x）
uv python pin 3.12.7    # 完全固定到第三碼
uv sync                 # 改完版本要重新 sync，uv 會自動重建 .venv
```

**確認目前用的是哪個 Python：**

```powershell
uv run python --version                                # 例：Python 3.12.7
uv run python -c "import sys; print(sys.executable)"   # 應該是 ...\uv\.venv\Scripts\python.exe
uv python find                                         # uv 會選用的 Python 路徑
uv python list --only-installed                        # uv 已下載的所有 Python
```

> 注意：直接打 `python --version`（沒有 `uv run`、也沒啟用 .venv）看到的是 Windows 本機的 Python，不是專案的。

[↑ 回到目錄](#目錄)

## 2. 下載套件並填入固定版本

uv 的好處是**指令會自動寫回檔案**，不用手動改 `pyproject.toml`。

```powershell
uv add requests==2.32.3         # 安裝並在 pyproject.toml 寫入 "requests==2.32.3"
uv add "requests>=2.32,<3"      # 只限制範圍（有 < > 符號要加引號）
uv add requests                 # 不指定 → 寫入 "requests>=目前最新版"
uv add --dev pytest==8.3.4      # 開發用套件，寫進 [dependency-groups] dev
```

### uv add 之後，uv.lock 也會更新嗎？

**會。** `uv add requests==2.32.3` 一次做三件事，三者自動保持一致，不用另外跑 `uv lock` 或 `uv sync`：

| 步驟 | 動到哪個檔案 | 做了什麼 |
|---|---|---|
| 1 | `pyproject.toml` | 在 `dependencies` 寫入 `"requests==2.32.3"` |
| 2 | `uv.lock` | 重新解析依賴，寫入 requests 和它的間接依賴（urllib3、idna、certifi、charset-normalizer）的確切版本與 hash |
| 3 | `.venv` | 實際把這些套件裝進去 |

想只做其中一部分時：

```powershell
uv add requests==2.32.3 --no-sync   # 只改 pyproject.toml 和 uv.lock，不裝進 .venv
uv add requests==2.32.3 --frozen    # 只改 pyproject.toml；uv.lock 不動、也不同步
```

**例外：手動編輯 `pyproject.toml`。** 自己直接改檔案時，`uv.lock` **不會**自動更新，要接著跑：

```powershell
uv lock    # 只更新 uv.lock
uv sync    # 更新 uv.lock（如有需要）並同步 .venv（通常用這個就好）
```

`uv run` 執行前也會自動檢查，發現不一致就先更新 `uv.lock` 和 `.venv`。

> 本專案的 `pyproject.toml` 已經有 `requests==2.32.3`，所以再跑一次 `uv add requests==2.32.3`，`uv.lock` 基本上不會有變化。可以用 `git diff uv.lock`（有進版控時）或比對檔案修改時間觀察。

**查有哪些版本：** 看 PyPI 頁面的 Release history（例如 https://pypi.org/project/requests/#history），或：

```powershell
uvx pip index versions requests   # 用 uvx 臨時跑 pip，列出 PyPI 上所有版本
```

**確認實際裝了哪個版本：**

```powershell
uv tree                 # 依賴樹，含間接依賴的版本
uv pip list             # .venv 裡所有套件
uv pip show requests    # 單一套件詳細資訊
```

> **不要用 `pip install --user`**：`--user` 會把套件裝到個人資料夾（`%APPDATA%\Python`），跑到 `.venv` 外面，而且不會寫進 `pyproject.toml`。uv 專案一律用 `uv add`。`--user` 只有 devcontainer（非 root 使用者）才需要。

`pyproject.toml` 和 `uv.lock` 的分工（兩層固定），見下面「4. 設定檔分工」。

[↑ 回到目錄](#目錄)

## 3. 執行 Python

```powershell
# 方法一：uv run（推薦，不用啟用環境，而且會先自動 sync）
uv run python -m pymethod     # 執行套件
uv run pymethod               # 執行 [project.scripts] 定義的指令
uv run python 某個腳本.py      # 執行單一 .py 檔
uv run python                 # 互動模式，exit() 離開
uv run pytest -v              # 跑測試

# 方法二：先啟用 .venv 再執行
.venv\Scripts\activate
python -m pymethod
deactivate
```

**VS Code：** `Ctrl+Shift+P` → **Python: Select Interpreter** → 選 `.venv\Scripts\python.exe`，之後按右上角 ▶ 或 F5 都會用這個環境。

### uv run 後面可以接什麼？

`uv run` 後面只接受兩種東西：

1. **一個 `.py` 檔案的路徑**（一定要寫 `.py` 副檔名）
2. **一個指令**（例如 `python`、`pytest`、`pymethod`）

| 你想執行 | 寫法 | 範例 |
|---|---|---|
| 一個 .py 檔 | `uv run 路徑\檔名.py` | `uv run src\main.py` |
| 一個模組或套件 | `uv run python -m 模組名稱` | `uv run python -m src.main`、`uv run python -m pymethod` |
| 安裝好的指令 | `uv run 指令名稱` | `uv run pymethod`、`uv run pytest -v` |

```powershell
uv run src\main.py               # ✓ 用「檔案路徑」執行：路徑用 \ 或 /，要寫 .py
uv run python -m src.main        # ✓ 用「模組名稱」執行：要加 python -m，名稱用 . 分隔，不寫 .py
uv run python -m pymethod        # ✓ 執行 pymethod 套件（會執行 src\pymethod\__main__.py）
uv run pymethod                  # ✓ 執行 pyproject.toml 的 [project.scripts] 定義的指令
```

**常見錯誤（實際遇過的）：**

```text
PS> uv run src\main
error: Failed to spawn: src\main
  cause: 系統找不到指定的檔案。 (os error 2)
```

→ 少了 `.py`。uv 把 `src\main` 當成一個「程式」去找，但沒有這個檔案。改成 `uv run src\main.py`。

```text
PS> uv run src.main
error: Failed to spawn: src.main
  cause: program not found
```

→ `src.main` 是**模組名稱**的寫法，要搭配 `python -m`。uv 把它當成一個叫 `src.main` 的指令，當然找不到。改成 `uv run python -m src.main`。

```text
PS> uv sync
uv: 無法將 'uv' 字詞辨識為 Cmdlet、函式、指令檔或可執行程式的名稱。
```

→ uv 還沒安裝，或裝完沒有重開終端機。見上面「安裝 uv」。

> **檔案路徑 vs 模組名稱**
> - 檔案路徑：`src\main.py`，用 `\` 或 `/` 分隔，有 `.py` → 直接給 `uv run` 或 `python`
> - 模組名稱：`src.main`，用 `.` 分隔，沒有 `.py` → 一定要加 `python -m`
>
> 另外，沒加 `uv run` 直接打 `python -m src.main`，用到的是 **Windows 本機的 Python**，不是專案 `.venv` 裡的 Python 3.12。

[↑ 回到目錄](#目錄)

## 4. 設定檔分工：pyproject.toml、uv.lock、.python-version

uv 專案裡有三個設定檔，各管不同的事：

| 檔案 | 管的是 | 誰寫的 | 必要嗎 |
|---|---|---|---|
| `pyproject.toml` | **我要什麼**（第三方套件）+ **我自己的套件長怎樣**（pymethod） | 手寫或 `uv init` 產生；`uv add` / `uv remove` 會自動修改 | 必要 |
| `uv.lock` | **實際裝了什麼**：包含間接依賴，全部是確切版本 | `uv add` / `uv sync` / `uv lock` **自動**產生與更新 | 自動產生，要進版控 |
| `.python-version` | 用哪個 Python 版本 | 手寫或 `uv python pin` 產生 | 建議有 |

一句話記：**pyproject.toml = 我要什麼 + 我的套件；uv.lock = 實際裝了什麼；.python-version = 用哪個 Python。**

跟 conda、devcontainer 最大的不同：uv **不需要 requirements.txt**，而且 lock 檔是**自動維護**的，不用手動匯出。

### 4-1. pyproject.toml vs uv.lock

**`pyproject.toml`**：你**直接**要用的套件，可以固定版本，也可以寫範圍

```toml
[project]
dependencies = [
    "requests==2.32.3",          # 直接用到的套件：完全固定（pip / uv 用兩個 ==）
]

[dependency-groups]
dev = [
    "pytest>=8",                 # 開發用套件：8 以上都可以（範圍）
]
```

**`uv.lock`**：所有**實際裝進去**的套件，一律是確切版本（實際檔案很長，這裡簡化）

```toml
version = 1                      # uv.lock 檔案格式的版本
requires-python = ">=3.12"       # 從 pyproject.toml 抄過來的 Python 版本要求

[[package]]                      # 每個 [[package]] = 一個套件
name = "certifi"                 # ← 你沒寫，是 requests 需要的（間接依賴）
version = "2026.11.20"           # 確切版本
source = { registry = "https://pypi.org/simple" }   # 從 PyPI 下載
sdist = { url = "...", hash = "sha256:af1c..." }    # 下載網址 + 雜湊值（確保檔案沒被竄改）

[[package]]
name = "colorama"                # ← 只有 Windows 才會裝（pytest 在 Windows 上需要）
...                              #    uv.lock 會同時記錄所有平台要裝什麼

[[package]]
name = "pytest"
version = "9.2.0"                # ← 你寫 >=8，這裡被「凍結」成確切的 9.2.0
...

[[package]]
name = "py-method-uv"            # ← 本專案自己
version = "0.1.0"
source = { editable = "." }      # 以可編輯模式從目前資料夾安裝
```

**`uv.lock` 不要手動改**，它完全由 uv 維護。

### 4-2. 為什麼會需要 lock 檔？

只看 `pyproject.toml` 時，有兩個地方會**隨時間自己改變**：

1. **寫範圍的套件**：`pytest>=8` 今天裝 9.2.0，三個月後可能裝到 9.5
2. **間接依賴**：requests 只要求 `urllib3>=1.21,<3`，所以每次重建都可能裝到不同版本的 urllib3

「上個月還好好的，重建環境後就壞了」，常常就是某個你根本沒寫的間接依賴自己升級了。`uv.lock` 把**所有**套件都釘死，就不會發生這種事。

### 4-3. 那可以不要 uv.lock 嗎？

**沒必要不要。** 在 conda 和 devcontainer，lock 檔要自己匯出、自己維護，所以是「選配」；但在 uv，`uv.lock` 是**自動產生、自動更新**的，你什麼都不用做，只要記得**把它加進 git**。

uv.lock 還有兩個好處是 conda / pip 的 lock 檔沒有的：

- **跨平台**：一份 `uv.lock` 同時記錄 Windows、macOS、Linux 各自要裝什麼（例如上面的 colorama 只在 Windows 裝）
- **有雜湊值**：下載的檔案跟 lock 裡記的不一樣就拒絕安裝，防止被竄改

如果還是想讓 `pyproject.toml` 本身就很明確，**直接用到的套件都用 `==` 固定**：

```toml
dependencies = [
    "requests==2.32.3",          # 完全固定
]

[dependency-groups]
dev = [
    "pytest==9.2.0",             # 把 >=8 改成確切版本
]
```

### 4-4. 日常操作：完整步驟

**加套件**（會同時改 pyproject.toml 和 uv.lock，並裝進 .venv）：

```powershell
uv add pandas==3.1.2              # 加正式依賴：寫進 [project] dependencies
uv add --dev pytest-cov           # 加開發用依賴：寫進 [dependency-groups] dev
uv remove pandas                  # 移除：從 pyproject.toml、uv.lock、.venv 一起刪掉
```

**升級套件**（在 pyproject.toml 允許的範圍內）：

```powershell
uv lock --upgrade-package pytest  # 只升級 pytest：更新 uv.lock 裡它的版本
uv lock --upgrade                 # 升級全部套件（小心使用）
uv sync                           # 照新的 uv.lock 更新 .venv
uv run pytest -v                  # 跑測試，確認升級後沒壞
```

**別人拿到專案後**（或你換一台電腦）：

```powershell
uv sync                           # 照 uv.lock 建立 .venv，版本跟你的一模一樣
uv sync --locked                  # 同上，但如果 uv.lock 跟 pyproject.toml 對不上就報錯（適合 CI 自動測試）
uv run pytest -v                  # 跑測試確認
```

**需要給不用 uv 的人一份 requirements.txt：**

```powershell
uv export --format requirements-txt --no-hashes > requirements.txt
```

- `uv export`：把 uv.lock 的內容轉成別的格式
- `--format requirements-txt`：轉成 pip 看得懂的 requirements.txt 格式
- `--no-hashes`：不要附雜湊值（比較好讀；要更安全就拿掉這個選項）
- 產生的檔案第一行是 `-e .`（安裝本專案），後面是所有套件的確切版本，每個間接依賴還會註明 `# via requests` 是誰需要它

**兩個檔都要進版控（git）：** `pyproject.toml` 給人看，`uv.lock` 給機器裝。只有 `.venv/` 不要進版控（已寫在 `.gitignore`）。

### 4-5. pyproject.toml 有什麼作用？

`pyproject.toml` 是 Python 官方的**專案設定檔**標準。在 uv 專案裡它是**最核心的檔案**，一個檔案同時管：

1. 第三方套件（在 conda 是 `environment.yml`、在 devcontainer 是 `requirements.txt` 的角色）
2. 你自己的套件 pymethod 怎麼安裝

**它怎麼產生的：** 這個專案的是手寫的；一般用 `uv init --package 專案名` 產生範本，之後 `uv add` / `uv remove` 會自動修改 `dependencies` 那段，其他段落要自己改。

逐段說明這個專案的 `pyproject.toml`：

```toml
[project]                               # 套件的基本資料
name = "py-method-uv"                   # 套件名稱（uv pip list 會看到這個名字）
version = "0.1.0"                       # 套件版本
description = "uv 環境練習"              # 簡短說明
readme = "README.md"                    # 說明文件（發佈到 PyPI 時會用到）
requires-python = ">=3.12"              # 需要 Python 3.12 以上；.python-version 必須在這個範圍內
dependencies = [                        # 正式依賴：執行時需要的第三方套件
    "requests==2.32.3",                 #   uv add 會自動加在這裡
]

[project.scripts]                       # 安裝後要建立的指令
pymethod = "pymethod.cli:main"          # 打 pymethod = 執行 pymethod/cli.py 的 main() 函式

[dependency-groups]                     # 開發用依賴：只有開發時需要（測試、格式化工具等）
dev = [                                 #   uv sync 預設會裝；uv sync --no-dev 就不裝
    "pytest>=8",                        #   uv add --dev 會自動加在這裡
]

[build-system]                          # 告訴 uv「用什麼工具打包這個套件」
requires = ["hatchling"]                # 需要 hatchling 這個打包工具（uv 會自動下載）
build-backend = "hatchling.build"       # 用 hatchling 來打包

[tool.hatch.build.targets.wheel]        # hatchling 的設定
packages = ["src/pymethod"]             # 套件程式碼在 src/pymethod（因為我們用 src layout）

[tool.pytest.ini_options]               # pytest 的設定
testpaths = ["tests"]                   # 跑 pytest 時去 tests/ 資料夾找測試
```

**重點：`[build-system]` 決定 uv 會不會安裝你自己的套件。**
有這段，`uv sync` 會把 pymethod 以可編輯模式裝進 `.venv`；**拿掉這段**，uv 會把專案當成「只是一堆腳本」，只裝第三方套件，不裝 pymethod。

**刪掉或改壞會怎樣（前兩項已實測）：**

```
整個 pyproject.toml 刪掉   → uv sync：error: No `pyproject.toml` found in current directory or any parent directory
只拿掉 [build-system]      → uv sync 不報錯，但 uv run python -m pymethod：No module named pymethod
拿掉 [project.scripts]     → uv run pymethod 找不到指令（python -m pymethod 還是能用）
拿掉 [tool.pytest...]      → pytest 改成掃整個資料夾，還是找得到 tests/（只是比較慢）
```

> 如果你只寫一兩個 `.py` 腳本，用 `uv init`（不加 `--package`）建立專案即可，它產生的 pyproject.toml 沒有 `[build-system]`，用 `uv run 腳本.py` 執行。

### 4-6. 對照另外兩種方式

| | 「我要什麼」 | 「實際裝了什麼」（lock） | 自己的套件 |
|---|---|---|---|
| uv | `pyproject.toml` | `uv.lock`（**自動**維護、跨平台） | 同一個 `pyproject.toml` |
| conda | `environment.yml` | `environment.lock.yml`（手動 `conda env export`，再改 pip 那行） | `pyproject.toml` |
| devcontainer | `requirements.txt` | `requirements.lock.txt`（手動 `pip freeze`） | `pyproject.toml` |

[↑ 回到目錄](#目錄)

## 常用指令

| 指令 | 用途 |
|---|---|
| `uv add rich` | 安裝套件，並自動寫進 pyproject.toml 和 uv.lock |
| `uv add --dev pytest-cov` | 安裝開發用套件（寫進 `[dependency-groups] dev`） |
| `uv remove rich` | 移除套件 |
| `uv sync` | 讓 .venv 和 uv.lock 一致 |
| `uv sync --no-dev` | 只裝正式依賴（不裝 pytest） |
| `uv lock --upgrade` | 升級 lock 裡的套件版本 |
| `uv python list` | 列出可用 / 已安裝的 Python |
| `uv python pin 3.11` | 改 .python-version |
| `uv init --package 新專案名` | 從零建立一個 src layout 的新專案 |

[↑ 回到目錄](#目錄)

## 練習題

- `uv add rich`，看 pyproject.toml 和 uv.lock 的變化，再 `uv run pymethod rich`
- `uv add --dev pytest-cov`，然後 `uv run pytest --cov=pymethod` 看測試覆蓋率
- 刪掉整個 `.venv/` 再 `uv sync`，體會一下重建有多快
- 在空資料夾試 `uv init --package`，比較它產生的檔案和這裡的差別
- 在 `env_info.py` 加一個函式（例如回傳作業系統名稱），並在 `tests/` 寫對應的測試

[↑ 回到目錄](#目錄)
