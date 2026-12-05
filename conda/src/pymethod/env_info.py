"""收集目前 Python 環境的資訊（純邏輯，不負責輸出）。"""
# 設計重點：這個檔案只「計算並回傳資料」，不 print 任何東西。
#   印出來的工作交給 cli.py。這樣邏輯可以單獨測試，以後要改成網頁或 JSON 輸出也不用動這裡。

# 讓型別提示（例如 str | None）在舊版 Python 也能用，並延後型別的解析
from __future__ import annotations

import os                     # 讀取環境變數（os.environ）
import sys                    # 取得 Python 版本、執行檔路徑、環境路徑
from collections.abc import Iterable, Mapping   # 型別提示用：「可迭代的東西」、「像 dict 的東西」
from dataclasses import dataclass               # 用來快速定義「只裝資料」的類別
from importlib import metadata                  # 查詢「已安裝套件」的資訊（例如版本）
from pathlib import Path                        # 物件導向的路徑操作（比字串拼接安全、跨平台）


# @dataclass：自動幫類別產生 __init__、__repr__、__eq__ 等方法，只要寫欄位就好
# frozen=True：建立後不能修改欄位（不可變），避免資料被意外改掉
@dataclass(frozen=True)
class EnvInfo:
    """一次收集到的環境資訊。"""

    python_version: str                 # Python 版本，例如 "3.12.7"
    executable: str                     # Python 執行檔的完整路徑
    env_type: str                       # 環境類型：container / conda / venv / system
    packages: dict[str, str | None]     # 套件名稱 → 版本；沒安裝的套件版本是 None


def get_package_version(name: str) -> str | None:
    """回傳已安裝套件的版本；沒安裝就回傳 None。"""
    try:
        # metadata.version() 會去查「目前這個 Python」裡安裝的套件資訊
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        # 找不到這個套件 → 不讓程式當掉，改回傳 None 表示「沒安裝」
        return None


def detect_env_type(
    environ: Mapping[str, str] | None = None,   # 環境變數；None = 用目前實際的 os.environ
    prefix: str | None = None,                  # 目前環境的路徑；None = 用 sys.prefix
    base_prefix: str | None = None,             # 原始 Python 的路徑；None = 用 sys.base_prefix
    dockerenv: Path = Path("/.dockerenv"),      # Docker 容器裡一定會有的檔案
) -> str:
    """判斷目前在哪種環境：container / conda / venv / system。

    參數都可以從外部傳入，方便測試時模擬不同環境；不傳就讀目前實際的值。
    （這種寫法叫「依賴注入」：把會變動的外部狀態改成參數，測試時就能塞假資料進去）
    """
    # 參數沒給（是 None）就用實際的值；有給就用給的值（測試時會給）
    environ = os.environ if environ is None else environ
    prefix = sys.prefix if prefix is None else prefix
    base_prefix = sys.base_prefix if base_prefix is None else base_prefix

    # 判斷順序很重要：由「最外層」往內判斷，先符合的先回傳

    # 1) 容器：Docker 會在根目錄放 /.dockerenv；VS Code Dev Containers 會設定 REMOTE_CONTAINERS 環境變數
    if dockerenv.exists() or "REMOTE_CONTAINERS" in environ:
        return "container"

    # 2) conda：conda activate 後會設定 CONDA_PREFIX；
    #    或是環境資料夾裡有 conda-meta/（conda 用來記錄已安裝套件的資料夾）
    if "CONDA_PREFIX" in environ or (Path(prefix) / "conda-meta").exists():
        return "conda"

    # 3) venv（uv 的 .venv 也是）：在虛擬環境裡，sys.prefix 會指向 .venv，
    #    而 sys.base_prefix 仍指向原本安裝的 Python，兩者不同就代表在虛擬環境裡
    if prefix != base_prefix:
        return "venv"

    # 4) 以上都不是：直接用系統安裝的 Python
    return "system"


def collect_env_info(packages: Iterable[str] = ("requests",)) -> EnvInfo:
    """把所有資訊收集成一個 EnvInfo。

    packages：要查版本的套件名稱，預設只查 requests。
    （預設值用 tuple 而不是 list，因為 list 當預設值會被所有呼叫共用，是常見的 bug 來源）
    """
    # sys.version_info 是一個具名 tuple，有 major / minor / micro 等欄位
    v = sys.version_info
    return EnvInfo(
        python_version=f"{v.major}.{v.minor}.{v.micro}",   # 組成 "3.12.7" 這樣的字串
        executable=sys.executable,                          # 目前正在執行的 python 執行檔路徑
        env_type=detect_env_type(),                         # 不傳參數 → 判斷「實際」的環境
        # dict comprehension：對每個套件名稱查版本，組成 {"requests": "2.32.3", ...}
        packages={name: get_package_version(name) for name in packages},
    )
