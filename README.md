# py-method：三種 Python 環境建立方式練習

| 資料夾 | 方式 | 環境放在哪 | 依賴寫在哪 |
|---|---|---|---|
| `conda/` | conda | conda 安裝目錄的 `envs/py-method-conda` | `environment.yml` |
| `uv/` | uv | 專案內的 `.venv/` | `pyproject.toml` + `uv.lock` |
| `devcontainer/` | Docker 容器 | 容器的系統 Python | `Dockerfile` + `requirements.txt` |

三個資料夾的 `src/` 和 `tests/` **內容完全一樣**，差別只在「怎麼建環境」。

## 目錄

- [第一次使用：安裝工具（每台電腦只要做一次）](#第一次使用安裝工具每台電腦只要做一次)
  - [conda（Miniforge）](#condaminiforge)
  - [uv](#uv)
  - [devcontainer](#devcontainer)
- [共用的程式結構（src layout）](#共用的程式結構src-layout)
- [執行（進入任一種環境後）](#執行進入任一種環境後)
- [三種方式速查：版本、套件、執行](#三種方式速查版本套件執行)
- [四種方式怎麼選：venv、uv、conda、devcontainer](#四種方式怎麼選venvuvcondadevcontainer)
  - [總表](#總表)
  - [各方式重點](#各方式重點)
  - [選擇建議](#選擇建議)
- [requirements.in：比 pip freeze 更好的管理方式](#requirementsin比-pip-freeze-更好的管理方式)
  - [pip freeze 的問題](#pip-freeze-的問題)
  - [流程：手寫 .in、編譯、同步](#流程手寫-in編譯同步)
  - [日常操作](#日常操作)
  - [開發用套件分開管理](#開發用套件分開管理)
  - [從現有的 pip freeze 檔轉換](#從現有的-pip-freeze-檔轉換)
  - [Windows 開發、Linux 部署時](#windows-開發linux-部署時)

## 第一次使用：安裝工具（每台電腦只要做一次）

以下指令都在 Windows 的 PowerShell 執行。每個工具裝完都要**關掉終端機再重開**，新的指令才會生效。

### conda（Miniforge）

```powershell
winget install CondaForge.Miniforge3     # 1) 安裝 Miniforge（預設裝在 C:\Users\你的名字\miniforge3）
```

```powershell
& "$env:USERPROFILE\miniforge3\Scripts\conda.exe" init powershell   # 2) 讓 PowerShell 認得 conda 指令
# &                      → PowerShell 的「呼叫運算子」：執行後面這個路徑的程式
# $env:USERPROFILE       → 你的使用者資料夾，例如 C:\Users\<你的帳號>
# miniforge3\Scripts\conda.exe → conda 程式本體（還沒 init 前只能用完整路徑呼叫它）
# init powershell        → 在 PowerShell 設定檔（$PROFILE）寫入 conda 的啟動程式碼
```

成功時，輸出最後會有這幾行（`profile.ps1` 出現 `modified` 才代表成功）：

```text
modified      C:\Users\<你的帳號>\Documents\PowerShell\profile.ps1
modified      C:\Users\<你的帳號>\Documents\WindowsPowerShell\profile.ps1

==> For changes to take effect, close and re-open your current shell. <==
```

3) 關掉終端機再重開（在 VS Code 裡要**整個關掉 VS Code 再重開**），提示字元前面出現 `(base)` 就成功了：

```text
(base) PS C:\Users\<你的帳號>\work\py-method>
```

> **為什麼要做第 2 步？** Miniforge 安裝時預設**不會**把 conda 加進 PATH。沒做 init 的話，打 `conda` 會出現：
> `conda: 無法將 'conda' 字詞辨識為 Cmdlet、函式、指令檔或可執行程式的名稱。`
>
> 不想改 PowerShell 設定，也可以從開始功能表開「**Miniforge Prompt**」，在那個視窗裡 conda 直接能用。
>
> 重開後如果出現「因為這個系統上已停用指令碼執行」，執行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 再重開（只影響你自己的帳號）。

### uv

```powershell
winget install astral-sh.uv     # 安裝 uv（winget 會自動加進 PATH，不用另外 init）
```

重開終端機後確認：

```powershell
uv --version                    # 印出版本號就成功了；出現「無法將 'uv' 字詞辨識」代表沒裝好或沒重開終端機
```

### devcontainer

- 安裝 **Docker Desktop** 並啟動
- VS Code 安裝擴充套件 **Dev Containers**（`ms-vscode-remote.remote-containers`）

確認 Docker 有在跑：

```powershell
docker info --format "{{.ServerVersion}}"   # 印出版本號 = Docker 正在執行；出現錯誤 = Docker Desktop 沒開
```

[↑ 回到目錄](#目錄)

## 共用的程式結構（src layout）

```
src/
└── pymethod/            # 套件本體
    ├── __init__.py      # 對外公開的 API 與版本號
    ├── __main__.py      # 讓 `python -m pymethod` 可以執行
    ├── env_info.py      # 純邏輯：收集 Python 版本、執行檔、環境類型、套件版本
    └── cli.py           # 介面：解析命令列參數、格式化輸出
tests/
├── test_env_info.py     # 測 env_info（用參數注入模擬 conda / venv / container）
└── test_cli.py          # 測輸出格式與 main()
pyproject.toml           # 套件資訊、build 設定、pytest 設定
```

設計重點：

- **src layout**：程式碼放在 `src/` 底下，必須「安裝」後才 import 得到，可以避免測試時意外 import 到沒安裝的版本。三種方式都用「可編輯模式 (`-e`)」安裝，改程式碼不用重裝。
- **邏輯和輸出分開**：`env_info.py` 只回傳資料（`EnvInfo`），`cli.py` 負責印出，這樣邏輯可以單獨測試。
- **可測試的設計**：`detect_env_type()` 的環境變數、路徑都能從參數傳入，測試時不用真的切換環境。

[↑ 回到目錄](#目錄)

## 執行（進入任一種環境後）

```bash
python -m pymethod                 # 顯示環境資訊
python -m pymethod requests rich   # 指定要查的套件
pymethod                           # 安裝後也可以直接當指令用
python -m pytest                   # 跑測試
python -m pytest -v                # 顯示每個測試名稱
```

[↑ 回到目錄](#目錄)

## 三種方式速查：版本、套件、執行

| | conda | uv | devcontainer |
|---|---|---|---|
| **Python 版本寫在** | `environment.yml` 的 `python=3.12` | `.python-version` | Dockerfile 的 `FROM python:3.12-...` |
| **確認 Python 版本** | `python --version`（先 activate） | `uv run python --version` | 容器內 `python --version` |
| **確認用的是哪個 Python** | `python -c "import sys; print(sys.executable)"` | `uv run python -c "import sys; print(sys.executable)"` | `which python` |
| **查套件有哪些版本** | `conda search requests` | `uvx pip index versions requests` | `pip index versions requests` |
| **安裝固定版本** | `conda install requests=2.32.3` | `uv add requests==2.32.3` | `pip install --user requests==2.32.3` |
| **版本寫進哪個檔案** | 手動寫進 `environment.yml` | **自動**寫進 `pyproject.toml` + `uv.lock` | 手動寫進 `requirements.txt` |
| **讓檔案生效** | `conda env update -f environment.yml --prune` | `uv sync` | Rebuild Container |
| **執行 Python** | `conda activate py-method-conda` → `python -m pymethod` | `uv run python -m pymethod` | `python -m pymethod` |

> 注意版本符號：conda 用單個 `=`（`requests=2.32.3`），pip / uv 用兩個 `==`（`requests==2.32.3`）。

各方式的詳細說明見各資料夾的 README。

[↑ 回到目錄](#目錄)

## 四種方式怎麼選：venv、uv、conda、devcontainer

> 本專案只有 conda、uv、devcontainer 三個資料夾；venv 是 Python 內建的最基本做法，放在這裡一起比較。

**一句話總結：**

- **venv**：只負責「隔離套件」，Python 內建
- **uv**：把 venv、pip、pip-tools、pyenv 合成一個極快的工具
- **conda**：能管理「非 Python 相依」（C / CUDA 函式庫）的跨語言環境管理器
- **devcontainer**：連作業系統和系統函式庫都一起固定的容器

### 總表

| | venv + pip | uv | conda | devcontainer |
|---|---|---|---|---|
| 本質 | Python 內建的隔離環境 | Rust 寫的整合式專案管理工具 | 跨語言的套件與環境管理器 | Docker 容器 |
| 速度 | 慢 | 極快（約快 10–100 倍，有全域快取） | 慢（相依解析較重） | 第一次建立很慢，之後快 |
| 固定 Python 版本 | 人工：用哪個 Python 建立就是哪個版本 | `.python-version`（缺的版本自動下載） | `environment.yml` 的 `python=` | Dockerfile 的 image tag |
| 完整鎖定（含間接依賴） | 要另外裝 pip-tools | `uv.lock` 內建，跨平台 | 要靠 conda-lock（或手動 export） | 要用工具產生 requirements.txt |
| 套件來源 | PyPI | PyPI | conda-forge（預編譯二進位檔） | 看容器裡用什麼 |
| 系統函式庫（CUDA、GDAL、MKL） | ❌ | ❌ | ✅ conda 的主要優勢 | ✅ 用 apt 裝進映像檔 |
| 環境位置 | 專案內 `.venv/` | 專案內 `.venv/` | 集中在 conda 的 `envs/` | 容器裡 |
| 要啟用環境嗎 | 要（`Activate.ps1` 常遇到 ExecutionPolicy 限制） | 不用，`uv run` 自動處理 | 要（`conda activate`）或用 `conda run` | 不用，容器本身就是環境 |
| 執行指令 | `.venv\Scripts\python -m pymethod` | `uv run python -m pymethod` | `conda run -n py-method-conda python -m pymethod` | `python -m pymethod` |
| 要進 Git 的檔案 | `requirements.in`、`requirements.txt` | `pyproject.toml`、`.python-version`、`uv.lock` | `environment.yml`（+ lock 檔） | `.devcontainer/`、`requirements.txt` |
| 不進 Git 的 | `.venv/` | `.venv/` | （環境不在專案裡） | （容器本身） |

四種方式都可以共用同一套 **src layout**（`src/pymethod/` + `tests/` + `pyproject.toml`），差別只在「環境定義檔」和「怎麼執行」。只要用 `pip install -e .` 或 `uv sync` 把專案裝進環境，執行入口都是 `python -m pymethod`，之後要換工具也不用改程式碼。

### 各方式重點

**1. venv（本專案沒有這個資料夾，僅供參考）**

```powershell
py -3.12 -m venv .venv                                  # 用 Python 3.12 建立 .venv（venv 無法自己決定版本，要用 py -3.12 指定）
.\.venv\Scripts\python.exe -m pip install pip-tools     # 安裝 pip-tools（才有 pip-compile / pip-sync）
.\.venv\Scripts\pip-compile requirements.in --generate-hashes   # requirements.in → requirements.txt（見下面 requirements.in 一節）
.\.venv\Scripts\pip-sync requirements.txt               # 讓 .venv 跟 requirements.txt 完全一致
.\.venv\Scripts\pip install -e . --no-deps              # 以可編輯模式安裝本專案（依賴已經在上一步裝好）
.\.venv\Scripts\python.exe -m pymethod                  # 直接用 .venv 裡的 python，不用 Activate，可以避開 ExecutionPolicy
```

- 優點：Python 內建、零依賴，公司電腦管制嚴格時也能用
- 缺點：Python 版本要人工控管；安裝慢；要多裝 pip-tools 才能完整鎖定

**2. uv**（詳見 [uv/README.md](uv/README.md)）

```powershell
uv init --package myproj    # 從零建立 src layout 專案（本專案的 uv/ 已經建好，不用再做）
uv python pin 3.12.7        # 寫入 .python-version
uv add pandas               # 安裝並自動寫進 pyproject.toml 和 uv.lock
uv run python -m pymethod   # 自動建立 / 同步 .venv 並執行（有 [build-system] 才會安裝本專案）
uv sync --frozen            # 別人 clone 後：嚴格照 uv.lock 重建，不更新 lock
```

- 優點：最快；一個工具管 Python 版本、套件、鎖定檔；不用啟用環境
- 缺點：只管 PyPI，無法處理 CUDA、GDAL 這類系統函式庫；工具本身還在快速演進

**3. conda**（詳見 [conda/README.md](conda/README.md)）

```powershell
conda env create -f environment.yml                  # 照 environment.yml 建立環境（-e . 會一起裝本專案）
conda activate py-method-conda                       # 啟用環境
python -m pymethod                                   # 執行
conda run -n py-method-conda python -m pymethod      # 或：不啟用，直接指定環境執行
conda-lock -f environment.yml -p win-64 -p linux-64  # （選用）產生跨平台鎖定檔，要另外安裝 conda-lock
```

- 優點：能裝預編譯的 C、CUDA、GDAL 函式庫，Windows 上的地理空間與 GPU 套件最穩
- 缺點：慢、環境肥大；conda 和 pip 混用容易打架；Anaconda 的預設 channel 在大型組織有商業授權問題，建議只用 conda-forge（例如 Miniforge）

**4. devcontainer**（詳見 [devcontainer/README.md](devcontainer/README.md)）

```json
{
    // Python 版本由 image tag 決定：至少寫到第三碼（3.12.7）；最嚴格是再加上 @sha256:... digest
    "image": "python:3.12.7-slim-bookworm",
    // --require-hashes：requirements.txt 要附 hash（由 pip-compile / uv pip compile 產生），下載的檔案不符就拒絕安裝
    "postCreateCommand": "pip install --require-hashes -r requirements.txt && pip install -e . --no-deps"
}
```

（本專案的 devcontainer 用 Dockerfile 建置，寫法不同，但概念一樣。）

- 優點：連作業系統與系統函式庫都一起固定，重現性最高；開發環境和部署環境幾乎一致；VS Code 整合良好
- 缺點：需要 Docker Desktop（大型企業要付費授權）；Windows 掛載資料夾讀寫較慢；GPU 要額外設定；第一次建立很耗時

### 選擇建議

| 情況 | 建議 |
|---|---|
| 一般資料分析、後端專案（預設） | **uv**：快、有 lock 檔、`pyproject.toml` 是標準格式，也避開 PowerShell 啟用腳本的權限問題 |
| 需要 GDAL / GEOS 地理空間套件，或特定 CUDA 版本 | **conda**（conda-forge），或 mamba / pixi；這類套件在 Windows 上用 pip 裝很常失敗 |
| 要部署，或團隊開發環境要完全一致 | **devcontainer**，裡面再用 uv 產生鎖定檔並安裝 |
| 不能裝任何額外工具（公司電腦管制） | **venv**，Python 內建 |

**混用注意：**

- 不要在同一個 conda 環境裡大量 `pip install`，兩套相依解析會互相覆蓋。一定要混用的話：先用 conda 裝底層的 C 函式庫，再用 pip（或 `uv pip install`）裝其餘套件
- uv 也相容舊流程：`uv venv` + `uv pip install -r requirements.txt` 就能直接取代 venv + pip，不用改專案結構，可以從這一步開始遷移

[↑ 回到目錄](#目錄)

## requirements.in：比 pip freeze 更好的管理方式

`requirements.in` 是**你手寫的意圖清單**，只列專案直接用到的套件；`requirements.txt` 交給**工具自動產生**，記錄完整、精確的版本。
兩者的分工就像 uv 的 `pyproject.toml`（我要什麼）和 `uv.lock`（實際裝了什麼）。

### pip freeze 的問題

`pip freeze > requirements.txt` 會把環境裡**所有東西**都倒出來：

```text
numpy==2.1.3            ← pandas 帶進來的
pandas==2.2.3           ← 你要的
python-dateutil==2.9.0  ← pandas 帶進來的
pytz==2024.2            ← pandas 帶進來的
six==1.16.0             ← python-dateutil 帶進來的
ipykernel==6.29.5       ← 你測試時順手裝的
```

半年後你會分不清楚：

- 哪些是自己要的套件，哪些只是相依套件帶進來的？
- 移除 pandas 時，哪些套件可以一起刪？
- 臨時裝的 debug 工具（ipykernel）也被寫進正式環境了

### 流程：手寫 .in、編譯、同步

**1) 手寫 `requirements.in`，只列頂層套件**（可以寫範圍、寫死版本、或不寫版本）：

```text
pandas>=2.2,<4         # 範圍
requests==2.32.3       # 寫死版本
polars                 # 不寫版本 → 用最新版
```

**2) 編譯成 `requirements.txt`：**

```powershell
uv pip compile requirements.in -o requirements.txt                    # 用 uv（快）
uv pip compile requirements.in -o requirements.txt --generate-hashes  # 加上 hash，安裝時可以驗證檔案沒被竄改
pip-compile requirements.in --generate-hashes                         # 或用 pip-tools（要先 pip install pip-tools）
```

產生的檔案會標註每個套件**是誰帶進來的**（實際輸出節錄）：

```text
# This file was autogenerated by uv via the following command:
#    uv pip compile requirements.in -o requirements.txt
certifi==2026.11.20
    # via requests              ← requests 需要它
numpy==2.5.5
    # via pandas                ← pandas 需要它
pandas==3.1.2
    # via -r requirements.in    ← 你在 requirements.in 寫的
requests==2.32.3
    # via -r requirements.in
```

**3) 讓環境和 requirements.txt 完全一致：**

```powershell
uv pip sync requirements.txt    # 或：pip-sync requirements.txt
```

`sync` 和 `pip install -r` 的差別：**sync 會移除清單上沒有的套件**，所以臨時裝的東西會被清掉，環境永遠跟檔案一致。

### 日常操作

| 要做的事 | 操作 |
|---|---|
| 新增套件 | 在 `.in` 加一行 → 重新 compile → sync |
| 移除套件 | 從 `.in` 刪掉 → 重新 compile → sync（間接依賴會一起清掉） |
| 只升級某個套件 | `uv pip compile requirements.in -o requirements.txt --upgrade-package pandas` |
| 全部升級 | 加上 `--upgrade` |
| 臨時測試套件 | 直接 `pip install`，下次 sync 時會被清掉 |

**原則：** 不要 `pip install` 一個新套件就算完成，也不要手動改 `requirements.txt`。一律改 `.in` 再重新編譯。

### 開發用套件分開管理

```text
# requirements-dev.in
-c requirements.txt     # 約束（constraint）：共用套件的版本必須跟正式環境一致
pytest
ruff
```

```powershell
uv pip compile requirements-dev.in -o requirements-dev.txt     # 編譯開發用的
uv pip sync requirements.txt requirements-dev.txt              # 開發環境：兩個一起裝
```

部署或建 Docker image 時，只裝 `requirements.txt`。

### 從現有的 pip freeze 檔轉換

1. 打開目前的 `requirements.txt`，挑出你**真正直接 import** 的套件，寫成 `requirements.in`
2. 執行 compile，比對新產生的版本和原本有沒有差異
3. 想維持原本的版本，就先在 `.in` 裡寫死，例如 `pandas==2.2.3`

### Windows 開發、Linux 部署時

有些套件只會出現在特定平台（例如 `colorama` 只在 Windows 被 pytest 需要）。在 Windows 上編譯出來的 `requirements.txt`，放到 Linux 容器裡可能裝不起來。解法是**指定目標平台編譯**：

```powershell
uv pip compile requirements.in -o requirements.txt --python-version 3.12 --python-platform linux
# --python-version 3.12      → 照 Python 3.12 解析版本
# --python-platform linux    → 照 Linux 平台解析（不會出現 Windows 專用套件）
```

或者直接在 devcontainer **裡面**執行 compile。

> **跟本專案 devcontainer 的關係：** `devcontainer/README.md` 第 4 節用的是 `requirements.txt` + `pip freeze` 產生 `requirements.lock.txt`。
> 改用 requirements.in 的話，對應關係是：`requirements.in`（你寫的）≈ 現在的 `requirements.txt`；編譯出來的 `requirements.txt` ≈ 現在的 `requirements.lock.txt`，而且有 `# via` 註解、不會混進臨時裝的套件。

[↑ 回到目錄](#目錄)
