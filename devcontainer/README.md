# Devcontainer 練習

## 目錄

- [資料結構](#資料結構)
- [前置需求](#前置需求)
- [使用步驟](#使用步驟)
- [1. 確定 Python 版本](#1-確定-python-版本)
- [2. 下載套件並填入固定版本](#2-下載套件並填入固定版本)
- [3. 執行 Python](#3-執行-python)
  - [先確認：你的終端機在容器裡嗎？](#先確認你的終端機在容器裡嗎)
  - [執行的寫法：檔案路徑 vs 模組名稱](#執行的寫法檔案路徑-vs-模組名稱)
  - [不進 VS Code，從 Windows 直接在容器裡執行](#不進-vs-code從-windows-直接在容器裡執行)
  - [常見錯誤（都是實際遇過的）](#常見錯誤都是實際遇過的)
- [4. 設定檔分工：requirements.txt、requirements.lock.txt、pyproject.toml](#4-設定檔分工requirementstxtrequirementslocktxtpyprojecttoml)
  - [4-1. requirements.txt vs requirements.lock.txt](#4-1-requirementstxt-vs-requirementslocktxt)
  - [4-2. 為什麼會需要 lock 檔？](#4-2-為什麼會需要-lock-檔)
  - [4-3. 那只用 requirements.txt 可以嗎？](#4-3-那只用-requirementstxt-可以嗎)
  - [4-4. 要用 lock 檔的話：完整步驟](#4-4-要用-lock-檔的話完整步驟)
  - [4-5. pyproject.toml 有什麼作用？](#4-5-pyprojecttoml-有什麼作用)
  - [4-6. 對照另外兩種方式](#4-6-對照另外兩種方式)
- [兩階段安裝](#兩階段安裝)
- [練習題](#練習題)

## 資料結構

```
devcontainer/
├── .devcontainer/
│   ├── devcontainer.json   # VS Code 怎麼開這個容器（用哪個 Dockerfile、裝哪些擴充、建好後執行什麼）
│   └── Dockerfile          # 容器的映像檔長怎樣（Python 版本、系統套件、第三方 Python 套件）
├── requirements.txt        # 第三方套件清單（建置映像檔時由 Dockerfile 安裝）
├── pyproject.toml          # 本專案套件 pymethod 的資訊（容器建好後以 -e 安裝）
├── src/pymethod/           # 套件程式碼（結構說明見上一層 README）
├── tests/                  # pytest 測試
└── README.md
```

[↑ 回到目錄](#目錄)

## 前置需求

- Docker Desktop（已啟動）
- VS Code + 擴充套件「Dev Containers」(`ms-vscode-remote.remote-containers`)

[↑ 回到目錄](#目錄)

## 使用步驟

1. 用 VS Code 開啟 **`devcontainer` 這個資料夾**（不是上一層 `py-method`，因為 VS Code 只找開啟資料夾底下的 `.devcontainer/`）
2. `Ctrl+Shift+P` → **Dev Containers: Reopen in Container**
3. 第一次會建置映像檔，需要幾分鐘。建好後 `postCreateCommand` 會自動安裝 pymethod 並跑一次測試
4. 進入容器後在終端機執行：

   ```bash
   python -m pymethod     # 環境類型應該是 container
   python -m pytest -v
   ```

[↑ 回到目錄](#目錄)

## 1. 確定 Python 版本

**版本寫在哪：** `.devcontainer/Dockerfile` 第一行的映像檔標籤（tag）

```dockerfile
FROM python:3.12-slim-bookworm      # 3.12 的最新小版號（每次重建可能不同，例如 3.12.7 → 3.12.8）
FROM python:3.12.7-slim-bookworm    # 完全固定到第三碼
```

可用的標籤在 Docker Hub：https://hub.docker.com/_/python （Tags 分頁）。
`slim` = 精簡版，`bookworm` = Debian 12。

**確認目前用的是哪個 Python**（在容器內的終端機）：

```bash
python --version                                  # 例：Python 3.12.14
which python                                      # /usr/local/bin/python
python -c "import sys; print(sys.executable)"
cat /etc/os-release                               # 確認你真的在容器裡（會顯示 Debian）
```

> VS Code 左下角顯示 **Dev Container: py-method devcontainer** 才代表終端機是在容器裡；沒有的話你用的是 Windows 本機的 Python。

**改 Python 版本：** 改 `FROM` 那行 → `Ctrl+Shift+P` → **Dev Containers: Rebuild Container**。

[↑ 回到目錄](#目錄)

## 2. 下載套件並填入固定版本

在容器內的終端機：

```bash
pip index versions requests             # 1) 查 PyPI 上有哪些版本
pip install --user --no-deps -e . # 自己的套件
pip install --user requests==2.32.3     # 2) 先裝起來試試看（Rebuild 後會消失）
pip install --user pytest
pip show requests                       # 3) 確認裝到的版本
```

4) **把版本寫進 `requirements.txt`**（這一步才是真正「存下來」）：

```text
requests==2.32.3
pandas==3.1.2
pytest>=8
```

5) **Rebuild Container**，讓套件裝進映像檔。

> 為什麼容器裡要加 `--user`？容器裡是非 root 的 `vscode` 使用者，沒有權限寫入系統的套件資料夾，`--user` 會改裝到 `~/.local`。
> 只有 devcontainer 要這樣；conda 環境和 uv 的 `.venv` 裡**不要**加 `--user`，否則套件會裝到環境外面。

> 為什麼要寫檔再 Rebuild？容器是用映像檔建出來的，直接 `pip install` 只存在這個容器裡，Rebuild 或換一台電腦就沒了。寫進 `requirements.txt` 才能讓任何人建出一模一樣的環境。

**版本寫法（pip / requirements.txt）：**

| 寫法 | 意思 |
|---|---|
| `requests==2.32.3` | 完全固定 |
| `requests>=2.32,<3` | 範圍 |
| `requests~=2.32.0` | 2.32.x 都可以 |

想連間接依賴都鎖住，可以用 `requirements.lock.txt`，見下面「4. 設定檔分工」。

[↑ 回到目錄](#目錄)

## 3. 執行 Python

在容器內的終端機（VS Code 的 `` Ctrl+` ``）：

```bash
python -m pymethod          # 執行套件
pymethod                    # 執行 [project.scripts] 定義的指令
python 某個腳本.py           # 執行單一 .py 檔
python                      # 互動模式，exit() 離開
python -m pytest -v         # 跑測試
```

不需要啟用任何環境：容器本身就是環境，裡面只有一個 Python。

**VS Code：** 容器裡的 Python 已經在 `devcontainer.json` 設好（`/usr/local/bin/python`），直接按右上角 ▶ 或 F5。

### 先確認：你的終端機在容器裡嗎？

看提示字元就知道：

```text
vscode@ef86adda6d53:/workspaces/devcontainer$     ← ✓ 在容器裡（Linux，使用者 vscode，@ 後面是容器 ID）
PS C:\Users\<你的帳號>\work\py-method\devcontainer>    ← ✗ 在 Windows 的 PowerShell，用的是本機 Python
```

VS Code 左下角顯示 **Dev Container: py-method devcontainer** 時，`` Ctrl+` `` 開的終端機才會在容器裡。

### 執行的寫法：檔案路徑 vs 模組名稱

容器裡只有一個 Python，不用 activate，直接用 `python`：

| 你想執行 | 寫法 | 範例 |
|---|---|---|
| 一個 .py 檔 | `python 路徑/檔名.py` | `python src/main.py` |
| 一個模組或套件 | `python -m 模組名稱` | `python -m src.main`、`python -m pymethod` |
| 安裝好的指令 | 直接打指令名稱 | `pymethod`、`pytest -v` |

```bash
python src/main.py          # ✓ 用「檔案路徑」執行：Linux 路徑用 /，要寫 .py
python -m src.main          # ✓ 用「模組名稱」執行：加 -m，名稱用 . 分隔，不寫 .py
python -m pymethod          # ✓ 執行 pymethod 套件（會執行 src/pymethod/__main__.py）
pymethod                    # ✓ 執行 [project.scripts] 定義的指令（放在 ~/.local/bin，remoteEnv 已加進 PATH）
```

`src/main.py` 執行後會印出：`請使用 python -m pymethod 來執行此程式，而不是直接執行此檔案。`

> **檔案路徑 vs 模組名稱**
> - 檔案路徑：`src/main.py`，用 `/` 分隔，有 `.py` → `python src/main.py`
> - 模組名稱：`src.main`，用 `.` 分隔，沒有 `.py` → `python -m src.main`
> - 小陷阱：`python src/pymethod/cli.py` 不會印出任何東西。cli.py 只「定義」了函式，沒有 `if __name__ == "__main__":` 去呼叫它；套件要用 `python -m pymethod` 執行，才會走 `__main__.py`。

### 不進 VS Code，從 Windows 直接在容器裡執行

容器要先開著（VS Code 開著這個容器時就是開著的）：

```powershell
docker ps                                                      # 1) 列出執行中的容器，找到 IMAGE 是 vsc-devcontainer-... 的那個，記下 CONTAINER ID
docker exec -u vscode -w /workspaces/devcontainer <容器ID> python -m pymethod
# docker exec  → 在「已經在執行的容器」裡執行一個指令
# -u vscode    → 用 vscode 使用者執行（跟 VS Code 終端機一樣；pymethod 是裝在這個使用者底下）
# -w /workspaces/devcontainer → 工作目錄設成專案資料夾
# <容器ID>     → 換成上一步看到的 CONTAINER ID，例如 ef86adda6d53
# python -m pymethod → 要在容器裡執行的指令
```

想進入容器的互動終端機：

```powershell
docker exec -it -u vscode -w /workspaces/devcontainer <容器ID> bash   # -it：互動模式，可以一直打指令；exit 離開
```

### 常見錯誤（都是實際遇過的）

**1. 路徑用了 Windows 的 `\`**

```text
vscode@...:/workspaces/devcontainer$ python src\main.py
python: can't open file '/workspaces/devcontainer/srcmain.py': [Errno 2] No such file or directory
```

→ 容器是 Linux，bash 會把 `\` 當成跳脫字元吃掉，`src\main.py` 變成 `srcmain.py`。容器裡路徑一律用 `/`：`python src/main.py`。

**2. `No module named pymethod` / `No module named pytest`**

```text
vscode@ef86adda6d53:/workspaces/devcontainer$ python -m pymethod
/usr/local/bin/python: No module named pymethod
```

→ 容器是用**舊的設定**建的（改了 `devcontainer.json`、`Dockerfile`、`requirements.txt` 之後沒有 Rebuild），pymethod 或 pytest 沒裝進去。
`Ctrl+Shift+P` → **Dev Containers: Rebuild Container**。重建後提示字元的容器 ID 會換掉。

**3. 編輯器顯示 `Import "pytest" could not be resolved`**

→ 跟上一個是同一件事：容器裡沒有 pytest，VS Code 的 Pylance 找不到它。Rebuild 後如果還在，`Ctrl+Shift+P` → **Developer: Reload Window**。

**4. 在 Windows PowerShell 裡打 `python -m pymethod`**

```text
PS C:\Users\...\devcontainer> python -m pymethod
...No module named pymethod
```

→ 這是 Windows 本機的 Python，不是容器。先確認提示字元是 `vscode@...$`（見上面「先確認：你的終端機在容器裡嗎？」）。

[↑ 回到目錄](#目錄)

## 4. 設定檔分工：requirements.txt、requirements.lock.txt、pyproject.toml

devcontainer 專案裡跟套件有關的設定檔有三個，各管不同的事：

| 檔案 | 管的是 | 誰寫的 | 必要嗎 |
|---|---|---|---|
| `requirements.txt` | **別人的**套件（requests、pandas、pytest） | 你手寫 | 必要 |
| `requirements.lock.txt` | 同上，但**包含間接依賴**，而且全部是確切版本 | `pip freeze` 自動產生 | 選配 |
| `pyproject.toml` | **你自己的**套件（pymethod） | 手寫（uv 的 `uv init` 會自動產生） | 用 `src/pymethod/` 套件結構就必要 |

一句話記：**requirements.txt = 我要什麼；lock = 實際裝了什麼；pyproject.toml = 我自己寫的套件長怎樣。**

（Python 版本不在這三個檔案裡，而是寫在 `.devcontainer/Dockerfile` 的 `FROM` 那行，見第 1 節。）

### 4-1. requirements.txt vs requirements.lock.txt

**`requirements.txt`**：你**直接**要用的套件，可以固定版本，也可以寫範圍

```text
requests==2.32.3     # 直接用到的套件：完全固定（pip 用兩個 ==）
pandas==3.1.2        # 直接用到的套件：完全固定
pytest>=8            # 直接用到的套件：8 以上都可以（範圍）
```

**`requirements.lock.txt`**：所有**實際裝進去**的套件，一律是確切版本

```text
certifi==2026.11.20          # ← 你沒寫，是 requests 需要的（間接依賴）
charset-normalizer==3.5.3    # ← 你沒寫，是 requests 需要的
idna==3.21                   # ← 你沒寫，是 requests 需要的
urllib3==...                 # ← 你沒寫，是 requests 需要的
numpy==...                   # ← 你沒寫，是 pandas 需要的
python-dateutil==...         # ← 你沒寫，是 pandas 需要的
pandas==3.1.2                # ← 你寫的，原樣保留
pytest==9.2.0                # ← 你寫 >=8，這裡被「凍結」成確切的 9.2.0
...                          #    實際上會有十幾行
```

### 4-2. 為什麼會需要 lock 檔？

只用 `requirements.txt` 時，有兩個地方會**隨時間自己改變**：

1. **寫範圍的套件**：`pytest>=8` 今天裝 9.2.0，三個月後 Rebuild 可能裝到 9.5
2. **間接依賴**：requests 只要求 `urllib3>=1.21,<3`，所以每次 Rebuild 都可能裝到不同版本的 urllib3

「上個月還好好的，Rebuild 後就壞了」，常常就是某個你根本沒寫的間接依賴自己升級了。lock 檔把**所有**套件都釘死，就不會發生這種事。

### 4-3. 那只用 requirements.txt 可以嗎？

**可以。** 練習和個人專案這樣就夠了。關鍵是**直接用到的套件都用 `==` 固定**：

```text
requests==2.32.3     # 完全固定
pandas==3.1.2        # 完全固定
pytest==9.2.0        # 把 >=8 改成確切版本
```

這樣只剩間接依賴會變，出問題的機率不高。以下情況才需要 lock 檔：

- 多人協作，要保證每個人環境完全一樣
- 正式上線的服務，不能接受 Rebuild 後行為改變
- 曾經被間接依賴升級搞壞過

### 4-4. 要用 lock 檔的話：完整步驟

**步驟 1：先 Rebuild 一次，得到乾淨的環境**

`Ctrl+Shift+P` → **Dev Containers: Rebuild Container**

> 為什麼要先 Rebuild？`pip freeze` 會列出「目前容器裡所有套件」，如果你之前用 `pip install --user` 臨時裝過東西，也會被寫進 lock 檔。先 Rebuild 可以確保 lock 檔只包含 `requirements.txt` 帶進來的套件。

**步驟 2：匯出**（在容器內的終端機）

```bash
pip freeze --exclude-editable > requirements.lock.txt   # 把目前所有套件和確切版本寫成檔案
```

- `pip freeze`：列出目前 Python 裡所有已安裝套件，格式是 `名稱==版本`
- `--exclude-editable`：排除用 `-e` 安裝的套件（也就是 pymethod 本身），因為它不是從 PyPI 裝的
- `> requirements.lock.txt`：把輸出存成檔案（不加的話只會印在螢幕上）
- 檔案會存在 `/workspaces/devcontainer/`，也就是你 Windows 上的 `devcontainer/` 資料夾（容器和本機共用這個資料夾）

**步驟 3：讓 Dockerfile 改用 lock 檔**

打開 `.devcontainer/Dockerfile`，把這兩行：

```dockerfile
# 把 requirements.txt 複製進映像檔
COPY requirements.txt /tmp/requirements.txt
# 升級 pip → 照 requirements.txt 安裝 → 裝完刪掉檔案（減少映像檔大小）
RUN pip install --upgrade pip \
    && pip install -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt
```

改成（只改 `COPY` 那行）：

```dockerfile
# 改成複製 lock 檔；複製進去後的檔名維持 /tmp/requirements.txt，所以下面不用改
COPY requirements.lock.txt /tmp/requirements.txt
# 照 lock 檔安裝，每個套件都是確切版本
RUN pip install --upgrade pip \
    && pip install -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt
```

> 注意：Dockerfile 的註解必須**獨立一行**、以 `#` 開頭。不能寫在 `\`（換行接續）後面，否則建置會失敗。

**步驟 4：Rebuild Container**，之後每次 Rebuild 裝到的版本都會跟匯出時一模一樣。

**之後要加或改套件時的流程：**

```text
1) 改 requirements.txt（例如加一行 rich==14.0.0）
2) Dockerfile 暫時改回 COPY requirements.txt
3) Rebuild Container                                  → 用新的 requirements.txt 建立環境
4) python -m pytest -v                                → 跑測試，確認沒壞
5) pip freeze --exclude-editable > requirements.lock.txt   → 重新匯出 lock 檔
6) Dockerfile 改回 COPY requirements.lock.txt，再 Rebuild 一次
```

**兩個檔都要進版控（git）：** `requirements.txt` 給人看（看得懂你要什麼），lock 檔給機器裝（保證一模一樣）。

> 覺得步驟太多？這正是 uv 的賣點：`uv add` 一個指令就同時更新「我要什麼」和 lock 檔。見 `../uv/README.md` 第 4 節。

### 4-5. pyproject.toml 有什麼作用？

`pyproject.toml` 是 Python 官方的**專案設定檔**標準。`pip install`、`pip freeze` 都**不會**產生或修改它，要自己手寫（或用 `uv init --package` 產生範本）。

**它怎麼被用到的：** `devcontainer.json` 的 `postCreateCommand` 會執行 `pip install --user --no-deps -e .`，那個 `.` 是「目前資料夾」，pip 會讀這裡的 `pyproject.toml`，照裡面的設定把 pymethod 裝進容器。

逐段說明這個專案的 `pyproject.toml`：

```toml
[project]                               # 套件的基本資料
name = "py-method-devcontainer"         # 套件名稱（pip list 會看到這個名字）
version = "0.1.0"                       # 套件版本
description = "devcontainer 環境練習"    # 簡短說明
requires-python = ">=3.12"              # 需要 Python 3.12 以上；Dockerfile 的 FROM 改成 3.11 的話 pip 會拒絕安裝
dependencies = [                        # 這個套件執行時需要的第三方套件
    "requests",                         # （實際由 requirements.txt 在建置時安裝，這裡是宣告用；
]                                       #   所以 postCreateCommand 才加 --no-deps，不重複安裝）

[project.scripts]                       # 安裝後要建立的指令
pymethod = "pymethod.cli:main"          # 打 pymethod = 執行 pymethod/cli.py 的 main() 函式
                                        # 指令會放在 ~/.local/bin（devcontainer.json 的 remoteEnv 已把它加進 PATH）

[build-system]                          # 告訴 pip「用什麼工具打包這個套件」
requires = ["hatchling"]                # 需要 hatchling 這個打包工具（pip 會自動下載）
build-backend = "hatchling.build"       # 用 hatchling 來打包

[tool.hatch.build.targets.wheel]        # hatchling 的設定
packages = ["src/pymethod"]             # 套件程式碼在 src/pymethod（因為我們用 src layout）
                                        # src/main.py 不在這裡面，所以它不屬於 pymethod 套件

[tool.pytest.ini_options]               # pytest 的設定
testpaths = ["tests"]                   # 跑 pytest 時去 tests/ 資料夾找測試
```

**刪掉它會怎樣：**

```
pip install -e .        → 錯誤：找不到 pyproject.toml 或 setup.py（postCreateCommand 失敗）
python -m pymethod      → No module named pymethod（自己的套件沒裝進去）
pymethod                → command not found（[project.scripts] 沒生效）
python -m pytest        → 測試裡的 from pymethod import ... 失敗
```

你在第一次開容器時看到的 `No module named pymethod`，就是 pymethod 還沒依照 `pyproject.toml` 安裝的結果。

> 如果你只寫一兩個 `.py` 腳本、用 `python 腳本.py` 執行，就用不到 pyproject.toml，只要 requirements.txt 就夠了；`postCreateCommand` 裡的 `pip install --user --no-deps -e .` 也要一起拿掉。

**加第三方套件只要改 `requirements.txt`**，pyproject.toml 平常不用動。

### 4-6. 對照另外兩種方式

| | 「我要什麼」 | 「實際裝了什麼」（lock） | 自己的套件 |
|---|---|---|---|
| devcontainer | `requirements.txt` | `requirements.lock.txt`（手動 `pip freeze`，再改 Dockerfile） | `pyproject.toml` |
| conda | `environment.yml` | `environment.lock.yml`（手動 `conda env export`，再改 pip 那行） | `pyproject.toml` |
| uv | `pyproject.toml` | `uv.lock`（`uv add` / `uv sync` **自動**更新） | 同一個 `pyproject.toml` |

[↑ 回到目錄](#目錄)

## 兩階段安裝

| 時機 | 做什麼 | 改了之後要 |
|---|---|---|
| 建置映像檔（Dockerfile） | 安裝 `requirements.txt` 的第三方套件 | **Rebuild Container** |
| 容器建好後（postCreateCommand） | `pip install --user -e .` 安裝本專案 | 不用重做（可編輯模式，改程式碼即時生效） |

[↑ 回到目錄](#目錄)

## 練習題

- 在 `requirements.txt` 加一個套件（例如 `rich`），然後 `Ctrl+Shift+P` → **Dev Containers: Rebuild Container**，再執行 `python -m pymethod rich`
- 把 Dockerfile 的 `python:3.12` 改成 `python:3.11`，Rebuild 後看印出的版本（`pyproject.toml` 要求 >=3.12，會發生什麼事？）
- 比較：容器裡 `which python` 和你 Windows 本機的 Python 是不同的
- 在 `env_info.py` 加一個函式（例如回傳作業系統名稱），並在 `tests/` 寫對應的測試

[↑ 回到目錄](#目錄)
