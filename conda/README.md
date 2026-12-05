# conda 練習

## 目錄

- [資料結構](#資料結構)
- [安裝 conda](#安裝-conda)
- [使用步驟](#使用步驟)
- [1. 確定 Python 版本](#1-確定-python-版本)
- [2. 下載套件並填入固定版本](#2-下載套件並填入固定版本)
  - [不能用指令把套件寫進 environment.yml 嗎？](#不能用指令把套件寫進-environmentyml-嗎)
  - [建議做法：先改檔案再同步](#建議做法先改檔案再同步)
- [3. 執行 Python](#3-執行-python)
  - [執行的寫法：檔案路徑 vs 模組名稱](#執行的寫法檔案路徑-vs-模組名稱)
  - [常見錯誤](#常見錯誤)
- [4. 設定檔分工：environment.yml、environment.lock.yml、pyproject.toml](#4-設定檔分工environmentymlenvironmentlockymlpyprojecttoml)
  - [4-1. environment.yml vs environment.lock.yml](#4-1-environmentyml-vs-environmentlockyml)
  - [4-2. 為什麼會需要 lock 檔？](#4-2-為什麼會需要-lock-檔)
  - [4-3. 那只用 environment.yml 可以嗎？](#4-3-那只用-environmentyml-可以嗎)
  - [4-4. 要用 lock 檔的話：完整步驟](#4-4-要用-lock-檔的話完整步驟)
  - [4-5. pyproject.toml 有什麼作用？](#4-5-pyprojecttoml-有什麼作用)
  - [4-6. 對照另外兩種方式](#4-6-對照另外兩種方式)
- [常用指令](#常用指令)
- [練習題](#練習題)

## 資料結構

```
conda/
├── environment.yml   # 環境定義：環境名稱、channel、Python 版本、第三方套件、安裝本專案
├── pyproject.toml    # 本專案套件 pymethod 的資訊（由 environment.yml 的 `pip: -e .` 安裝）
├── src/pymethod/     # 套件程式碼（結構說明見上一層 README）
├── tests/            # pytest 測試
└── README.md
```

conda 的環境**不在專案資料夾裡**，而是集中放在 conda 安裝目錄的 `envs/` 底下，用「名稱」來切換。

[↑ 回到目錄](#目錄)

## 安裝 conda

建議裝 **Miniforge**（預設用 conda-forge，免授權問題）：

```powershell
winget install CondaForge.Miniforge3     # 1) 安裝 Miniforge（裝在 C:\Users\你的名字\miniforge3）
```

**2) 讓 PowerShell 認得 conda（一定要做，只要做一次）**

Miniforge 安裝時**不會**把 conda 加進 PATH，所以這時打 `conda` 會出現「無法將 'conda' 字詞辨識...」。
這時還不能直接打 `conda init`（因為 conda 還找不到），要用**完整路徑**呼叫：

```powershell
& "$env:USERPROFILE\miniforge3\Scripts\conda.exe" init powershell
# &                      → PowerShell 的「呼叫運算子」：執行後面這個路徑的程式（路徑有引號時一定要加）
# $env:USERPROFILE       → 你的使用者資料夾，例如 C:\Users\<你的帳號>
# miniforge3\Scripts\conda.exe → conda 程式本體
# init powershell        → 在 PowerShell 設定檔寫入 conda 的啟動程式碼，之後每次開 PowerShell 都會自動載入 conda
```

成功的輸出（實際執行結果，只節錄重點）：

```text
no change     C:\Users\<你的帳號>\miniforge3\Scripts\conda.exe
...
modified      C:\Users\<你的帳號>\miniforge3\shell\condabin\conda-hook.ps1
...
modified      C:\Users\<你的帳號>\Documents\PowerShell\profile.ps1          ← PowerShell 7（pwsh）的設定檔
modified      C:\Users\<你的帳號>\Documents\WindowsPowerShell\profile.ps1   ← Windows PowerShell 5 的設定檔

==> For changes to take effect, close and re-open your current shell. <==
```

- `no change`：這個檔案原本就是對的，不用改
- `modified`：init 修改了這個檔案；**最後兩行 `profile.ps1` 出現 `modified` 才代表成功**

**3) 關掉終端機再重開**

- 在 VS Code 裡：**整個關掉 VS Code 再重開**（VS Code 的終端機會沿用 VS Code 啟動時的環境，只開新終端機可能不夠）
- 重開後提示字元前面出現 `(base)` 就成功了：

```text
(base) PS C:\Users\<你的帳號>\work\py-method\conda>
```

```powershell
conda --version     # 確認 conda 能用，例如印出 conda 26.9.4
conda env list      # 列出所有環境；一開始只有 base
```

> 不想改 PowerShell 設定的話，也可以從開始功能表開「**Miniforge Prompt**」，在那個視窗裡 conda 直接能用。

[↑ 回到目錄](#目錄)

## 使用步驟

```powershell
cd conda
conda env create -f environment.yml   # 建立環境，並以可編輯模式安裝 pymethod
conda activate py-method-conda        # 啟用環境
python -m pymethod                    # 環境類型應該是 conda
python -m pytest -v                   # 跑測試
conda deactivate                      # 離開環境
```

> `environment.yml` 裡的 `-e .` 是相對於 yml 所在的資料夾，所以要在 `conda/` 底下執行。

[↑ 回到目錄](#目錄)

## 1. 確定 Python 版本

**版本寫在哪：** `environment.yml` 的 `dependencies` 裡

```yaml
  - python=3.12      # 鎖定 3.12.x，conda 會挑最新的 3.12 小版號
  - python=3.12.7    # 想要完全固定，就寫到第三碼
```

**確認目前用的是哪個 Python：**

```powershell
conda activate py-method-conda
python --version                                   # 例：Python 3.12.7
python -c "import sys; print(sys.executable)"      # 應該在 ...\envs\py-method-conda\ 底下
where python                                       # 列出 PATH 上所有 python，第一個就是實際用到的
conda list python                                  # conda 記錄的 python 版本
```

> 如果 `sys.executable` 不在 `envs\py-method-conda\` 底下，代表環境沒啟用成功，用到的是別的 Python。

**改 Python 版本：** 改 `environment.yml` 的 `python=` 後，刪掉環境重建最乾淨：

```powershell
conda deactivate
conda env remove -n py-method-conda
conda env create -f environment.yml
```

[↑ 回到目錄](#目錄)

## 2. 下載套件並填入固定版本

```powershell
conda activate py-method-conda
conda search requests                 # 1) 查 conda-forge 上有哪些版本
conda install requests=2.32.3         # 2) 安裝指定版本（conda 用單個 =）
conda list requests                   # 3) 確認裝到的版本
```

4) **把版本寫回 `environment.yml`**（`conda install` 不會自動改檔案，忘了寫的話別人重建就沒有這個套件）：

```yaml
dependencies:
  - requests=2.32.3        # conda 套件：單個 =
  - pip:
      - some-pkg==1.0.0    # pip 套件：兩個 ==
```

5) 以後都改 yml 再同步，不要只用指令裝（為什麼？見下面「建議做法：先改檔案再同步」）：

```powershell
conda env update -f environment.yml --prune
```

**只有 PyPI 有的套件**（`conda search` 找不到）：用 pip 裝，寫在 `pip:` 底下

```powershell
pip index versions some-pkg           # 查 PyPI 上有哪些版本
pip install some-pkg==1.0.0
conda install pandas=3.1.2
conda list pandas
conda env update -f environment.yml --prune #建議在裡面改再更新 用這個
```

> **不要加 `--user`**：`pip install --user` 會把套件裝到個人資料夾（`%APPDATA%\Python`），跑到 conda 環境外面，環境就不再隔離。`--user` 只有 devcontainer（非 root 使用者）才需要。

**版本寫法：**

| 寫法 | conda | pip |
|---|---|---|
| 完全固定 | `requests=2.32.3` | `requests==2.32.3` |
| 範圍 | `requests>=2.32,<3` | `requests>=2.32,<3` |
| 固定小版號 | `requests=2.32` （= 2.32.*） | `requests~=2.32.0` |

想連間接依賴都鎖住，可以用 `environment.lock.yml`，見下面「4. 設定檔分工」。

### 不能用指令把套件寫進 environment.yml 嗎？

**不能。** conda 沒有像 `uv add` 那種「安裝並自動寫進檔案」的指令。`conda install` 只改變環境，不會碰 `environment.yml`。

| | 安裝 | 寫進設定檔 |
|---|---|---|
| uv | `uv add pandas==3.1.2` | **自動**寫進 `pyproject.toml` |
| conda | `conda install pandas=3.1.2` | **不會**，要手動改 `environment.yml` |

**最接近的指令是 `--from-history` 匯出，但不建議直接用：**

```powershell
conda env export --from-history > environment.yml
# conda env export → 把目前環境的套件列出來
# --from-history   → 只列你「明確用指令裝過」的套件（例如 pandas=3.1.2），不含間接依賴
# > environment.yml → 把結果「整個覆蓋」原本的 environment.yml
```

缺點：

- `pip:` 區段通常會不見 → `- -e .` 消失 → 重建環境時 pymethod 不會被安裝
- 你在檔案裡寫的註解會全部消失
- 匯出後還是要手動檢查、補回 `pip:` 那段，並沒有比較省事

> 想要 `uv add` 那種體驗又需要 conda 套件，可以研究 **pixi**：它用 conda 的套件，有 `pixi add pandas` 會自動寫進設定檔（不過用的是自己的 `pixi.toml`，不是 `environment.yml`）。

### 建議做法：先改檔案再同步

意思是：**把 `environment.yml` 當成「唯一的標準」**。要加或改套件，先改這個檔案，再用指令讓環境照著檔案更新。

**做法 A：先裝再寫（容易出錯）✗**

```text
conda install pandas=3.1.2      → 環境有 pandas 了
（忘了寫進 environment.yml）    → 檔案沒有 pandas
```

→ **環境和檔案不一致**。下次重建環境或給別人用，就不會有 pandas，程式出現 `No module named pandas`。

**做法 B：先改檔案再同步（建議）✓**

```text
1) 改 environment.yml，加一行 - pandas=3.1.2      → 檔案有 pandas
2) conda env update -f environment.yml --prune    → 環境照檔案更新，也有 pandas
```

→ **檔案和環境永遠一致**，因為環境就是照檔案裝出來的。

**完整範例：加入 pandas**

1) 打開 `environment.yml`，在 `dependencies` 加一行：

```yaml
dependencies:
  - python=3.12
  - requests=2.32.3
  - pytest>=8
  - pandas=3.1.2        # ← 新增這行（conda 用單個 =）
  - pip
  - pip:
      - -e .            # pip 區段放最後，conda 套件寫在它上面
```

2) 同步到環境（在 `conda/` 資料夾執行）：

```powershell
conda env update -f environment.yml --prune
```

3) 確認：

```powershell
conda list pandas               # 列出 pandas 的版本，應該是 3.1.2
python -m pymethod pandas       # 用本專案的程式查，應該印出 pandas: 3.1.2
```

**同步指令拆開來看：**

```powershell
conda env update -f environment.yml --prune
# conda env update   → 更新一個「已經存在」的環境（還沒建立過要用 conda env create）
# -f environment.yml → 照這個檔案更新；環境名稱也是從檔案的 name: 讀的，所以不用加 -n
# --prune            → 環境裡有、但檔案裡沒列的套件會被移除
```

它會比對檔案和環境：

| 情況 | 會做什麼 |
|---|---|
| 檔案有、環境沒有 | 安裝 |
| 兩邊都有，但版本不同 | 改成檔案寫的版本 |
| 環境有、檔案沒有 | 加了 `--prune` 就移除；沒加就保留 |

**之後的習慣：**

| 想做什麼 | 改 environment.yml | 再執行 |
|---|---|---|
| 加套件 | 加一行 `- 套件=版本` | `conda env update -f environment.yml --prune` |
| 改版本 | 改那一行的版本號 | 同上 |
| 刪套件 | 刪掉那一行 | 同上（`--prune` 會幫你移除） |

[↑ 回到目錄](#目錄)

## 3. 執行 Python

```powershell
# 方法一：先啟用環境再執行（最常用）
conda activate py-method-conda
python -m pymethod            # 執行套件
python 某個腳本.py            # 執行單一 .py 檔
python                        # 進入互動模式，exit() 離開
python -m pytest -v           # 跑測試

# 方法二：不啟用，直接指定環境執行
conda run -n py-method-conda python -m pymethod
```

**VS Code：** `Ctrl+Shift+P` → **Python: Select Interpreter** → 選 `py-method-conda`，之後按右上角 ▶ 或 F5 都會用這個環境。

### 執行的寫法：檔案路徑 vs 模組名稱

conda 本身不負責「執行」，它只負責準備環境。**啟用環境後，就是用一般的 `python` 指令執行**：

| 你想執行 | 寫法（先 `conda activate py-method-conda`） | 範例 |
|---|---|---|
| 一個 .py 檔 | `python 路徑\檔名.py` | `python src\main.py` |
| 一個模組或套件 | `python -m 模組名稱` | `python -m src.main`、`python -m pymethod` |
| 安裝好的指令 | 直接打指令名稱 | `pymethod`、`pytest -v` |

```powershell
conda activate py-method-conda   # 先啟用環境；提示字元前面會出現 (py-method-conda)
python src\main.py               # ✓ 用「檔案路徑」執行：路徑用 \ 或 /，要寫 .py
python -m src.main               # ✓ 用「模組名稱」執行：加 -m，名稱用 . 分隔，不寫 .py
python -m pymethod               # ✓ 執行 pymethod 套件（會執行 src\pymethod\__main__.py）
pymethod                         # ✓ 執行 pyproject.toml 的 [project.scripts] 定義的指令
```

**不 activate，用 `conda run` 指定環境：**

```powershell
conda run -n py-method-conda python src\main.py      # -n：指定環境名稱，在那個環境裡執行後面的指令
conda run -n py-method-conda python -m pymethod      # 模組也一樣，前面加 conda run -n 環境名稱 就好
conda run -n py-method-conda pymethod                # 安裝好的指令也可以
```

> `conda run` 後面要接「指令」，所以執行 .py 檔時**一定要寫 `python`**：
> `conda run -n py-method-conda src\main.py` ✗（`src\main.py` 不是指令）
> `conda run -n py-method-conda python src\main.py` ✓

> **檔案路徑 vs 模組名稱**
> - 檔案路徑：`src\main.py`，用 `\` 或 `/` 分隔，有 `.py` → `python src\main.py`
> - 模組名稱：`src.main`，用 `.` 分隔，沒有 `.py` → `python -m src.main`
> - 小陷阱：`python src\pymethod\cli.py` 不會印出任何東西。cli.py 只「定義」了函式，沒有 `if __name__ == "__main__":` 去呼叫它；套件要用 `python -m pymethod` 執行，才會走 `__main__.py`。

### 常見錯誤

**1. `conda` 指令找不到（實際遇過的）**

```text
PS> conda env create -f environment.yml
conda: 無法將 'conda' 字詞辨識為 Cmdlet、函式、指令檔或可執行程式的名稱。
```

→ 兩種可能：

- **還沒安裝**：`winget install CondaForge.Miniforge3`
- **裝了，但 PowerShell 還不認得 conda**（最常見）：Miniforge 安裝時預設**不會**把 conda 加進 PATH，要執行一次 `conda init`：

```powershell
& "$env:USERPROFILE\miniforge3\Scripts\conda.exe" init powershell   # 用完整路徑呼叫 conda，讓它設定 PowerShell
# & 是 PowerShell 的「呼叫運算子」：執行後面這個路徑的程式
# $env:USERPROFILE 是你的使用者資料夾，例如 C:\Users\你的名字
# init powershell 會在你的 PowerShell 設定檔（$PROFILE）加入 conda 的啟動程式碼
```

執行完**關掉終端機再重開**，提示字元前面出現 `(base)` 就成功了。之後 `conda` 指令就能用。

> 不想改 PowerShell 設定的話，也可以從開始功能表開「**Miniforge Prompt**」，在那個視窗裡 conda 直接可以用。

**2. `conda activate` 失敗**

```text
CondaError: Run 'conda init' before 'conda activate'
```

→ 同上，執行一次 `conda init powershell` 再重開終端機。

如果重開後出現「因為這個系統上已停用指令碼執行」，代表 PowerShell 不允許執行設定檔，執行下面這行（只影響你自己的帳號）再重開：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned   # 允許執行本機的腳本（例如 conda 寫進 $PROFILE 的程式碼）
```

**3. `No module named pymethod` 或 `No module named pytest`**

→ 通常是**忘了 `conda activate py-method-conda`**，用到 Windows 本機的 Python。確認方法：

```powershell
python -c "import sys; print(sys.executable)"   # 應該在 ...\envs\py-method-conda\ 底下
```

**4. init 成功了，VS Code 的終端機還是找不到 conda（實際遇過的）**

```text
PS C:\Users\<你的帳號>\work\py-method\conda> conda activate py-method-conda
conda: 無法將 'conda' 字詞辨識為 Cmdlet、函式、指令檔或可執行程式的名稱。
```

→ 先確認 `conda init` 真的成功了：輸出裡 `profile.ps1` 那兩行要是 `modified`（見上面「安裝 conda」）。
→ 如果成功了還是不行：VS Code 的終端機會沿用 **VS Code 啟動時**的環境，只開新終端機不一定夠。**整個關掉 VS Code 再重開**，提示字元前面出現 `(base)` 才算好。

**5. `EnvironmentNameNotFound`：找不到環境（實際遇過的）**

```text
(base) PS C:\Users\<你的帳號>\work\py-method\conda> conda activate py-method-conda
EnvironmentNameNotFound: Could not find conda environment: py-method-conda
You can list all discoverable environments with `conda info --envs`.

Invoke-Expression: 無法將引數繫結至參數 'Command'，因為它是空的字串。
```

→ conda 能用了（有 `(base)`），但**環境還沒建立**：跳過了 `conda env create` 這一步。
→ 下面那行 `Invoke-Expression ... 空的字串` 是上一個錯誤連帶產生的，不用理它。

```powershell
conda env list                          # 列出所有環境；沒看到 py-method-conda 就是還沒建
conda env create -f environment.yml     # 建立環境（只要做一次；最後出現 done 和 conda activate 提示就成功）
conda activate py-method-conda          # 再啟用，提示字元會從 (base) 變成 (py-method-conda)
```

**整體順序（每一步都要做完才能做下一步）：**

```text
1) winget install CondaForge.Miniforge3                              → 安裝 conda（每台電腦一次）
2) & "$env:USERPROFILE\miniforge3\Scripts\conda.exe" init powershell → 讓 PowerShell 認得 conda（每台電腦一次）
3) 整個關掉 VS Code 再重開                                            → 提示字元出現 (base)
4) conda env create -f environment.yml                               → 建立環境（每個專案一次）
5) conda activate py-method-conda                                    → 進入環境（每次開終端機都要）
6) python src\main.py / python -m pytest -v                          → 執行
```

| 錯誤訊息 | 卡在哪一步 |
|---|---|
| `conda: 無法將 'conda' 字詞辨識...` | 第 1～3 步沒完成 |
| `EnvironmentNameNotFound` | 第 4 步沒做 |
| `No module named pymethod / pytest / pandas` | 第 5 步沒做（用到本機 Python），或套件沒寫進 environment.yml |

[↑ 回到目錄](#目錄)

## 4. 設定檔分工：environment.yml、environment.lock.yml、pyproject.toml

conda 專案裡有三個設定檔，各管不同的事：

| 檔案 | 管的是 | 誰寫的 | 必要嗎 |
|---|---|---|---|
| `environment.yml` | 環境本身：Python 版本 + **別人的**套件（requests、pytest） | 你手寫 | 必要 |
| `environment.lock.yml` | 同上，但**包含間接依賴**，而且全部是確切版本 | `conda env export` 自動產生 | 選配 |
| `pyproject.toml` | **你自己的**套件（pymethod） | 手寫（uv 的 `uv init` 會自動產生） | 用 `src/pymethod/` 套件結構就必要 |

一句話記：**environment.yml = 我要什麼；lock = 實際裝了什麼；pyproject.toml = 我自己寫的套件長怎樣。**

### 4-1. environment.yml vs environment.lock.yml

**`environment.yml`**：你**直接**要用的東西，可以固定版本，也可以寫範圍

```yaml
name: py-method-conda          # 環境名稱，conda activate 時用這個名字
channels:
  - conda-forge                # 從 conda-forge 這個套件來源下載
dependencies:
  - python=3.12                # Python 版本：3.12.x 都可以（範圍）
  - requests=2.32.3            # 直接用到的套件：完全固定（conda 用單個 =）
  - pytest>=8                  # 直接用到的套件：8 以上都可以（範圍）
  - pip                        # 安裝 pip 本身，下面的 pip: 區段才能用
  - pip:                       # 以下交給 pip 從 PyPI 安裝
      - -e .                   # 以可編輯模式安裝本專案（讀 pyproject.toml）
```

**`environment.lock.yml`**：所有**實際裝進去**的套件，一律是確切版本

```yaml
name: py-method-conda
channels:
  - conda-forge
dependencies:
  - certifi=2026.11.20         # ← 你沒寫，是 requests 需要的（間接依賴）
  - idna=3.21                  # ← 你沒寫，是 requests 需要的
  - urllib3=2.8.0              # ← 你沒寫，是 requests 需要的
  - openssl=...                # ← 你沒寫，是 Python 本身需要的（conda 連系統函式庫都管）
  - python=3.12.16             # ← 你寫 3.12，這裡被「凍結」成確切的 3.12.16
  - pytest=9.2.0               # ← 你寫 >=8，這裡被「凍結」成確切的 9.2.0
  - requests=2.32.3            # ← 你寫的，原樣保留
  - ...                        # 實際上會有幾十行
  - pip:
      - py-method-conda==0.1.0 # ← 本專案，匯出後要手動改回 -e .（見 4-3）
prefix: /path/to/envs/py-method-conda   # ← 環境在這台電腦上的路徑
```

### 4-2. 為什麼會需要 lock 檔？

只用 `environment.yml` 時，有兩個地方會**隨時間自己改變**：

1. **寫範圍的套件**：`python=3.12` 今天裝到 3.12.16，之後可能裝到 3.12.17；`pytest>=8` 今天裝 9.2.0，三個月後可能裝 9.5
2. **間接依賴**：requests 只要求 `urllib3>=1.21,<3`，所以每次重建環境都可能裝到不同版本的 urllib3

「上個月還好好的，重建環境後就壞了」，常常就是某個你根本沒寫的間接依賴自己升級了。lock 檔把**所有**套件都釘死，就不會發生這種事。

### 4-3. 那只用 environment.yml 可以嗎？

**可以。** 練習和個人專案這樣就夠了。關鍵是**直接用到的套件都固定版本**：

```yaml
dependencies:
  - python=3.12.16             # 寫到第三碼 = 完全固定
  - requests=2.32.3            # 完全固定
  - pytest=9.2.0               # 把 >=8 改成確切版本
```

這樣只剩間接依賴會變，出問題的機率不高。以下情況才需要 lock 檔：

- 多人協作，要保證每個人環境完全一樣
- 正式上線的服務，不能接受重建後行為改變
- 曾經被間接依賴升級搞壞過

### 4-4. 要用 lock 檔的話：完整步驟

**步驟 1：匯出**

```powershell
conda activate py-method-conda                          # 先進入要匯出的環境
conda env export --no-builds > environment.lock.yml     # 把環境裡所有套件寫成檔案
```

- `conda env export`：列出目前環境裡的所有套件和確切版本
- `--no-builds`：不記錄 build 編號（例如 `pyhd8ed1ab_1`），比較不會因為平台差異裝不起來
- `> environment.lock.yml`：把輸出存成檔案（不加的話只會印在螢幕上）
- 執行時會出現 `CondaExportWarning ... installed via pip` 警告，指的是用 `-e .` 裝的本專案，屬於正常現象

**步驟 2：手動修改一處（一定要做）**

打開 `environment.lock.yml`，找到檔案最後的 `pip:` 區段：

```yaml
  - pip:
      - py-method-conda==0.1.0     # ✗ 匯出時寫成這樣：去 PyPI 找這個套件，但它只存在你電腦上
```

改成：

```yaml
  - pip:
      - -e .                       # ✓ 改回從目前資料夾安裝本專案
```

> 不改的話，重建時會出現 `CondaEnvException: Pip failed`。（已實測：改之前失敗，改之後 11 個測試全部通過）

最後一行的 `prefix:` 是環境在你電腦上的路徑，在同一台電腦重建不影響；要給別人用的話可以刪掉。

**步驟 3：用 lock 檔重建環境**

```powershell
conda deactivate                                    # 先離開環境，才能刪除它
conda env remove -n py-method-conda                 # 刪掉舊環境
conda env create -f environment.lock.yml            # 照 lock 檔建立，版本跟匯出時一模一樣
conda activate py-method-conda                      # 進入新環境
python -m pytest -v                                 # 跑測試，確認環境正常
```

**之後要加或改套件時的流程：**

```powershell
# 1) 改 environment.yml（例如加一行 - pandas=3.1.2）
conda env update -f environment.yml --prune         # 2) 依 environment.yml 更新環境；--prune 會移除檔案裡沒列的套件
python -m pytest -v                                 # 3) 跑測試，確認沒壞
conda env export --no-builds > environment.lock.yml # 4) 重新匯出 lock 檔
# 5) 再做一次「步驟 2」：把 py-method-conda==0.1.0 改回 -e .
```

**限制：** conda 匯出的 lock 檔**只適用於同一種作業系統**。Windows 匯出的檔案拿到 Linux 用，可能因為套件名稱或版本不同而失敗。需要跨平台 lock 檔，可以研究 [conda-lock](https://github.com/conda/conda-lock) 這個工具。

**兩個檔都要進版控（git）：** `environment.yml` 給人看（看得懂你要什麼），lock 檔給機器裝（保證一模一樣）。

### 4-5. pyproject.toml 有什麼作用？

`pyproject.toml` 是 Python 官方的**專案設定檔**標準。`conda install`、`pip install`、`conda env export` 都**不會**產生或修改它，要自己手寫（或用 `uv init --package` 產生範本）。

**它怎麼被用到的：** `environment.yml` 最後的 `pip: - -e .`，會讓 pip 讀「目前資料夾（`.`）」的 `pyproject.toml`，照裡面的設定把 pymethod 裝進環境。

逐段說明這個專案的 `pyproject.toml`：

```toml
[project]                               # 套件的基本資料
name = "py-method-conda"                # 套件名稱（conda list / pip list 會看到這個名字）
version = "0.1.0"                       # 套件版本
description = "conda 環境練習"           # 簡短說明
requires-python = ">=3.12"              # 這個套件需要 Python 3.12 以上，版本不符 pip 會拒絕安裝
dependencies = [                        # 這個套件執行時需要的第三方套件
    "requests",                         # （實際由 environment.yml 用 conda 安裝，這裡是宣告用）
]

[project.scripts]                       # 安裝後要建立的指令
pymethod = "pymethod.cli:main"          # 打 pymethod = 執行 pymethod/cli.py 的 main() 函式

[build-system]                          # 告訴 pip「用什麼工具打包這個套件」
requires = ["hatchling"]                # 需要 hatchling 這個打包工具（pip 會自動下載）
build-backend = "hatchling.build"       # 用 hatchling 來打包

[tool.hatch.build.targets.wheel]        # hatchling 的設定
packages = ["src/pymethod"]             # 套件程式碼在 src/pymethod（因為我們用 src layout）

[tool.pytest.ini_options]               # pytest 的設定
testpaths = ["tests"]                   # 跑 pytest 時去 tests/ 資料夾找測試
```

**刪掉它會怎樣：**

```
conda env create -f environment.yml   → 前面 conda 套件都裝好了，但最後 pip -e . 那步失敗
python -m pymethod                    → No module named pymethod（自己的套件沒裝進去）
pymethod                              → 找不到指令（[project.scripts] 沒生效）
python -m pytest                      → 測試裡的 from pymethod import ... 失敗
```

> 如果你只寫一兩個 `.py` 腳本、用 `python 腳本.py` 執行，就用不到 pyproject.toml，把 `environment.yml` 裡的 `- -e .` 那行拿掉即可。

**加第三方套件只要改 `environment.yml`**，pyproject.toml 平常不用動。

### 4-6. 對照另外兩種方式

| | 「我要什麼」 | 「實際裝了什麼」（lock） | 自己的套件 |
|---|---|---|---|
| conda | `environment.yml` | `environment.lock.yml`（手動 `conda env export`，再改 pip 那行） | `pyproject.toml` |
| uv | `pyproject.toml` | `uv.lock`（`uv add` / `uv sync` 自動更新） | 同一個 `pyproject.toml` |
| devcontainer | `requirements.txt` | `requirements.lock.txt`（手動 `pip freeze`） | `pyproject.toml` |

[↑ 回到目錄](#目錄)

## 常用指令

| 指令 | 用途 |
|---|---|
| `conda env list` | 列出所有環境 |
| `conda list` | 列出目前環境的套件（pymethod 會顯示 channel 為 pypi） |
| `conda install rich` | 安裝套件（記得同步寫回 environment.yml） |
| `conda env update -f environment.yml --prune` | 依 yml 更新環境，`--prune` 會移除 yml 沒列的套件 |
| `conda env export --from-history` | 匯出「你明確裝過」的套件 |
| `conda env remove -n py-method-conda` | 刪除環境 |

[↑ 回到目錄](#目錄)

## 練習題

- 在 `environment.yml` 加 `rich`，用 `conda env update -f environment.yml --prune` 更新，再 `python -m pymethod rich`
- 把 `python=3.12` 改成 `3.11`，刪掉環境重建，看印出的版本
- 執行 `conda env list`，找到環境實際存放的位置
- 在 `env_info.py` 加一個函式（例如回傳作業系統名稱），並在 `tests/` 寫對應的測試

[↑ 回到目錄](#目錄)
