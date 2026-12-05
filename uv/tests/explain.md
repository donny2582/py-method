# `uv run pytest -v` 怎麼找到這裡的測試檔

pytest 不需要你告訴它檔名，它靠**設定檔 + 命名規則**自動找到測試。
這份文件一步一步說明：從你按下 Enter，到畫面出現 `11 passed`，中間發生了什麼。

## 目錄

- [0. 這行指令拆開來看](#0-這行指令拆開來看)
- [1. 找到設定檔](#1-找到設定檔)
- [2. 依命名規則找檔案](#2-依命名規則找檔案)
- [3. 依命名規則找函式](#3-依命名規則找函式)
- [4. 測試怎麼找到 `src/` 的程式碼](#4-測試怎麼找到-src-的程式碼)
- [5. 測試檔裡用到的 pytest 功能](#5-測試檔裡用到的-pytest-功能)
  - [assert：判斷通過或失敗](#assert判斷通過或失敗)
  - [fixture：測試的前置準備](#fixture測試的前置準備)
- [6. 看懂測試結果](#6-看懂測試結果)
  - [全部通過（`-v` 模式，實際輸出）](#全部通過-v-模式實際輸出)
  - [有測試失敗（實際輸出：故意把 `is None` 改成 `is not None`）](#有測試失敗實際輸出故意把-is-none-改成-is-not-none)
- [整條路徑](#整條路徑)
- [自己驗證：只列出、不執行](#自己驗證只列出不執行)
- [常用變化](#常用變化)

## 0. 這行指令拆開來看

```powershell
uv run pytest -v
# uv run  → 先確認 .venv 跟 pyproject.toml / uv.lock 一致（必要時自動 sync），再用 .venv 的 Python 執行後面的指令
# pytest  → 執行 .venv 裡安裝的 pytest
# -v      → verbose（詳細模式）：每個測試的名稱和結果都列出來
```

`uv run` 的好處：不用手動 activate，也不會不小心用到 Windows 本機的 Python。

如果你已經手動啟用 `.venv`，下面兩行效果一樣：

```powershell
.venv\Scripts\activate        # 手動啟用 .venv；提示字元前面會出現 (py-method-uv)
python -m pytest -v            # 這時的 python 就是 .venv 裡的 Python
```

沒 activate 就直接打 `pytest` 或 `python -m pytest`，會用到 Windows 本機的 Python，通常會出現 `No module named pytest`。

[↑ 回到目錄](#目錄)

## 1. 找到設定檔

在 `uv/` 資料夾執行 `uv run pytest` 時，pytest 會**從目前資料夾往上**找設定檔（`pytest.ini`、`pyproject.toml`、`tox.ini`、`setup.cfg`），找到 `pyproject.toml` 裡的：

```toml
[tool.pytest.ini_options]    # pytest 只讀 pyproject.toml 裡「這一段」，其他段落不管
testpaths = ["tests"]        # 沒指定要跑什麼的話，就去 tests/ 資料夾找測試
```

找到設定檔的那個資料夾就是 pytest 的**根目錄（rootdir）**。用 `-v` 執行時，開頭會印出這些資訊（示意；版本號和路徑依你的電腦為準）：

```text
============================= test session starts ==============================
platform win32 -- Python 3.12.x, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\...\py-method\uv\.venv\Scripts\python.exe
rootdir: C:\Users\...\py-method\uv
configfile: pyproject.toml
testpaths: tests
collecting ... collected 11 items
```

逐行說明：

| 這一行 | 意思 |
|---|---|
| `platform win32 -- Python 3.12.x` | 在 Windows 上，用 Python 3.12.x 執行 |
| `pytest-9.2.0` | pytest 的版本 |
| `-- C:\Users\...\py-method\uv\.venv\Scripts\python.exe` | 實際用到的 Python 執行檔（確認路徑在 `uv\.venv\` 底下，代表用的是專案的虛擬環境） |
| `rootdir: C:\Users\...\py-method\uv` | pytest 的根目錄 |
| `configfile: pyproject.toml` | 讀到的設定檔 |
| `testpaths: tests` | 從設定檔讀到的測試資料夾 |
| `collected 11 items` | 總共找到 11 個測試 |

[↑ 回到目錄](#目錄)

## 2. 依命名規則找檔案

在 `tests/` 裡，pytest 只收集**檔名符合 `test_*.py` 或 `*_test.py`** 的檔案：

```text
tests/
├── test_env_info.py   ✅ 符合 test_*.py → 收集
├── test_cli.py        ✅ 符合 test_*.py → 收集
└── explain.md         ❌ 不是 .py → 不收集
```

所以：

- 新增 `tests/helpers.py`：不會被當成測試檔（可以放共用的輔助函式）
- `src/main.py`：不會被收集（不在 `tests/` 裡，檔名也不符合）
- 想新增測試檔：檔名一定要 `test_` 開頭，例如 `tests/test_new_feature.py`

[↑ 回到目錄](#目錄)

## 3. 依命名規則找函式

在每個測試檔裡，pytest 只執行 **`test_` 開頭的函式**：

```python
def test_main_prints_report(capsys):   # ✅ test_ 開頭 → 會被當成測試執行
    ...

def make_fake_info():                  # ❌ 不是 test_ 開頭 → 不會執行，可以當輔助函式給測試呼叫
    ...

@pytest.fixture                        # ❌ fixture 不是測試，是「前置準備」（見第 5 節）
def no_docker(tmp_path):
    ...
```

[↑ 回到目錄](#目錄)

## 4. 測試怎麼找到 `src/` 的程式碼

測試檔最上面寫的是：

```python
from pymethod.env_info import detect_env_type   # 從「已安裝的」pymethod 套件匯入函式
```

pytest **並沒有直接連到 `src/`**，這行 import 能成功，是因為 pymethod 已經**安裝**進 `.venv` 了。
`pyproject.toml` 裡有 `[build-system]`，所以 `uv sync`（或 `uv run` 自動觸發的 sync）會把本專案以可編輯模式（等同 `pip install -e .`）裝進 `.venv`：

```toml
[build-system]                       # 有這段，uv 才會把本專案當成「套件」安裝
requires = ["hatchling"]             # 用 hatchling 打包
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/pymethod"]          # 套件程式碼在 src/pymethod
```

可編輯模式的意思是：uv 不複製程式碼，而是**指向 `src/pymethod/`**。所以你改了 `src/` 裡的程式碼，測試馬上就會用到新版本，不用重新安裝。

pytest 本身則來自這段（dev 依賴，`uv sync` 預設會一起裝）：

```toml
[dependency-groups]
dev = [
    "pytest>=8",                     # uv add --dev pytest 會自動加在這裡
]
```

常見錯誤：

```text
ModuleNotFoundError: No module named 'pymethod'   → pyproject.toml 少了 [build-system]，uv 沒把本專案裝進 .venv
No module named pytest                            → 用了 uv sync --no-dev，或沒用 uv run、也沒 activate（用到本機 Python）
uv: 無法將 'uv' 字詞辨識為 Cmdlet...              → uv 還沒安裝，或裝完沒重開終端機（見 ../README.md「安裝 uv」）
```

[↑ 回到目錄](#目錄)

## 5. 測試檔裡用到的 pytest 功能

### assert：判斷通過或失敗

```python
assert get_package_version("surely-not-installed-xyz") is None
# assert 後面的條件成立（True）→ 什麼都不會發生，測試通過（PASSED）
# 條件不成立（False）       → 拋出 AssertionError，測試失敗（FAILED）
```

### fixture：測試的前置準備

```python
@pytest.fixture                       # 標記這個函式是 fixture
def no_docker(tmp_path):              # tmp_path 也是 fixture（pytest 內建）：每個測試一個全新的暫存資料夾
    return tmp_path / "no-dockerenv"  # 回傳一個不存在的路徑

def test_detect_venv(no_docker):      # 參數名稱寫 no_docker → pytest 自動呼叫上面的函式，把回傳值傳進來
    ...
```

本專案用到的 pytest 內建 fixture：

| fixture | 用途 | 用在哪 |
|---|---|---|
| `tmp_path` | 每個測試一個全新的暫存資料夾，測完自動清掉 | 模擬 `/.dockerenv`、`conda-meta/` |
| `capsys` | 攔截 `print` 的輸出，讓測試可以檢查印了什麼 | `test_main_prints_report` |

[↑ 回到目錄](#目錄)

## 6. 看懂測試結果

### 全部通過（`-v` 模式，實際輸出）

```text
tests/test_cli.py::test_format_report_lists_all_fields PASSED            [  9%]
tests/test_cli.py::test_main_prints_report PASSED                        [ 18%]
tests/test_env_info.py::test_get_package_version_installed PASSED        [ 27%]
...
============================== 11 passed in 0.03s ==============================
```

- `tests/test_cli.py::test_main_prints_report`：格式是「**檔案::函式**」，就是這個測試的「地址」
- `PASSED`：通過
- `[ 18%]`：目前跑到全部測試的百分之幾

不加 `-v` 的話只會印一排點，每個 `.` 代表一個通過的測試：

```text
...........                                                              [100%]
11 passed in 0.03s
```

### 有測試失敗（實際輸出：故意把 `is None` 改成 `is not None`）

```text
F                                                                        [100%]
=================================== FAILURES ===================================
_______________________ test_get_package_version_missing _______________________

    def test_get_package_version_missing():
        """沒安裝的套件要回傳 None，而不是讓程式當掉。"""
        # 用一個不可能存在的套件名稱
>       assert get_package_version("surely-not-installed-xyz") is not None
E       AssertionError: assert None is not None
E        +  where None = get_package_version('surely-not-installed-xyz')

tests/test_env_info.py:24: AssertionError
=========================== short test summary info ============================
FAILED tests/test_env_info.py::test_get_package_version_missing - AssertionEr...
1 failed in 0.02s
```

怎麼讀：

| 符號 / 行 | 意思 |
|---|---|
| `F` | 這個測試失敗（Failed）；通過是 `.` |
| `____ test_get_package_version_missing ____` | 哪一個測試失敗 |
| `>` 開頭的行 | **失敗在哪一行** |
| `E` 開頭的行 | **錯誤說明**：`assert None is not None` → 實際拿到的值是 `None` |
| `+  where None = get_package_version(...)` | pytest 幫你展開：`None` 是這個函式呼叫回傳的 |
| `tests/test_env_info.py:24` | 檔案和行號，可以直接點過去 |
| `short test summary info` | 最後的摘要：列出所有失敗的測試 |

[↑ 回到目錄](#目錄)

## 整條路徑

```text
uv run pytest -v
  → uv 確認 .venv 是最新的（必要時 sync），用 .venv 的 Python 執行 pytest
  → 從目前資料夾往上找設定檔：找到 pyproject.toml，得到 testpaths = ["tests"]
  → 在 tests/ 找 test_*.py：找到 test_env_info.py、test_cli.py
  → 匯入這兩個檔案；檔案裡的 from pymethod ... 從「已安裝的」pymethod 匯入（-e 指向 src/pymethod）
  → 在每個檔案找 test_ 開頭的函式：共 11 個
  → 一個一個執行；需要 fixture 的先準備好 fixture
  → 每個函式裡的 assert 都成立 → PASSED；有一個不成立 → FAILED
  → 印出總結：11 passed
```

[↑ 回到目錄](#目錄)

## 自己驗證：只列出、不執行

```powershell
uv run pytest --collect-only -q
# --collect-only → 只做「收集」這一步，列出會跑哪些測試，但不執行
# -q             → quiet（精簡模式），只列出測試的「地址」
```

實際輸出：

```text
tests/test_cli.py::test_format_report_lists_all_fields
tests/test_cli.py::test_main_prints_report
tests/test_env_info.py::test_get_package_version_installed
tests/test_env_info.py::test_get_package_version_missing
tests/test_env_info.py::test_detect_container_by_dockerenv
tests/test_env_info.py::test_detect_container_by_env_var
tests/test_env_info.py::test_detect_conda_by_env_var
tests/test_env_info.py::test_detect_conda_by_conda_meta
tests/test_env_info.py::test_detect_venv
tests/test_env_info.py::test_detect_system
tests/test_env_info.py::test_collect_env_info_matches_running_python

11 tests collected in 0.01s
```

[↑ 回到目錄](#目錄)

## 常用變化

```powershell
uv run pytest                          # 跑全部（精簡輸出：一排點）
uv run pytest -v                       # 跑全部，列出每個測試名稱和結果
uv run pytest tests/test_cli.py        # 只跑一個檔案
uv run pytest tests/test_cli.py::test_main_prints_report   # 只跑一個函式（用「檔案::函式」指定）
uv run pytest -k detect                # 只跑名稱含 "detect" 的測試（實測：6 passed, 5 deselected）
uv run pytest -x                       # 遇到第一個失敗就停，不繼續跑後面的
uv run pytest -s                       # 不攔截 print，測試裡的 print 會直接顯示（除錯用）
uv run pytest --lf                     # 只重跑「上次失敗」的測試（last failed）
```

[↑ 回到目錄](#目錄)
