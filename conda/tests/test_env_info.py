"""測試 env_info.py 的每個函式。"""
# pytest 規則：檔名 test_*.py、函式名 test_* 才會被當成測試執行
# 每個測試函式裡用 assert 檢查結果：條件成立 = 通過（PASSED），不成立 = 失敗（FAILED）

import sys          # 拿實際的 Python 版本、執行檔路徑來比對

import pytest       # 測試框架；這裡用到它的 @pytest.fixture

# 匯入要測試的函式；能匯入是因為 pymethod 已經用 -e 安裝進環境了
from pymethod.env_info import collect_env_info, detect_env_type, get_package_version


# ---------- get_package_version ----------

def test_get_package_version_installed():
    """已安裝的套件要回傳版本字串。"""
    # pytest 正在執行這個測試，所以 pytest 一定有安裝 → 不應該是 None
    assert get_package_version("pytest") is not None


def test_get_package_version_missing():
    """沒安裝的套件要回傳 None，而不是讓程式當掉。"""
    # 用一個不可能存在的套件名稱
    assert get_package_version("surely-not-installed-xyz") is None


# ---------- detect_env_type ----------
# 這些測試都「自己傳參數」給 detect_env_type，模擬不同環境，
# 所以不管你在 conda、uv 還是容器裡跑測試，結果都一樣。

@pytest.fixture
def no_docker(tmp_path):
    """一個不存在的 /.dockerenv 路徑，模擬「不在容器裡」。"""
    # fixture：測試的「前置準備」。測試函式的參數名稱寫 no_docker，pytest 就會自動呼叫這個函式並把回傳值傳進去
    # tmp_path：pytest 內建的 fixture，每個測試都會拿到一個全新的暫存資料夾，測完自動清掉
    # 這裡只回傳路徑、不建立檔案 → .exists() 會是 False → 模擬不在容器裡
    return tmp_path / "no-dockerenv"


def test_detect_container_by_dockerenv(tmp_path):
    """有 /.dockerenv 檔案 → 判斷為 container。"""
    dockerenv = tmp_path / ".dockerenv"     # 在暫存資料夾裡準備一個路徑
    dockerenv.touch()                       # touch：建立一個空檔案（模擬 Docker 放的那個檔案）
    # prefix 和 base_prefix 相同、環境變數是空的 → 唯一的線索就是 dockerenv 存在
    assert detect_env_type(environ={}, prefix="/p", base_prefix="/p", dockerenv=dockerenv) == "container"


def test_detect_container_by_env_var(no_docker):
    """有 REMOTE_CONTAINERS 環境變數 → 判斷為 container。"""
    env = {"REMOTE_CONTAINERS": "true"}     # 用 dict 假裝成環境變數
    assert detect_env_type(environ=env, prefix="/p", base_prefix="/p", dockerenv=no_docker) == "container"


def test_detect_conda_by_env_var(no_docker):
    """有 CONDA_PREFIX 環境變數 → 判斷為 conda。"""
    env = {"CONDA_PREFIX": "/opt/conda/envs/x"}     # conda activate 後會設定這個變數
    assert detect_env_type(environ=env, prefix="/p", base_prefix="/p", dockerenv=no_docker) == "conda"


def test_detect_conda_by_conda_meta(tmp_path, no_docker):
    """環境資料夾裡有 conda-meta/ → 判斷為 conda（就算沒有 CONDA_PREFIX）。"""
    (tmp_path / "conda-meta").mkdir()       # 在暫存資料夾裡建立 conda-meta 子資料夾
    prefix = str(tmp_path)                  # 把暫存資料夾當成「環境路徑」
    assert detect_env_type(environ={}, prefix=prefix, base_prefix=prefix, dockerenv=no_docker) == "conda"


def test_detect_venv(no_docker):
    """prefix 和 base_prefix 不同 → 判斷為 venv。"""
    # 模擬 uv 的 .venv：環境路徑在專案裡，原始 Python 在 /usr
    assert detect_env_type(environ={}, prefix="/proj/.venv", base_prefix="/usr", dockerenv=no_docker) == "venv"


def test_detect_system(no_docker):
    """以上都不符合 → 判斷為 system。"""
    assert detect_env_type(environ={}, prefix="/usr", base_prefix="/usr", dockerenv=no_docker) == "system"


# ---------- collect_env_info ----------

def test_collect_env_info_matches_running_python():
    """收集到的資訊要跟「正在跑測試的這個 Python」一致。"""
    # 一次查兩個套件：一個一定有裝、一個一定沒裝
    info = collect_env_info(["pytest", "surely-not-installed-xyz"])

    # 版本開頭要等於目前 Python 的「主版號.次版號.」，例如 "3.12."
    assert info.python_version.startswith(f"{sys.version_info.major}.{sys.version_info.minor}.")
    # 執行檔路徑要等於目前正在執行的 python
    assert info.executable == sys.executable
    # 有裝的要有版本，沒裝的要是 None
    assert info.packages["pytest"] is not None
    assert info.packages["surely-not-installed-xyz"] is None
