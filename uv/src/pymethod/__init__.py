"""pymethod：用來比較 conda / uv / devcontainer 三種環境的小套件。"""
# ↑ 模組最上面的三引號字串叫 docstring（說明文件），help(pymethod) 時會顯示

# __init__.py 的作用：
#   1. 有這個檔案，Python 才會把 pymethod/ 資料夾當成「套件」
#   2. `import pymethod` 時，這個檔案會被執行
#   3. 在這裡 import 的東西，別人可以直接 `from pymethod import ...` 拿到，
#      不用知道它實際放在哪個檔案（例如不用寫 from pymethod.env_info import ...）

# 從同套件的 env_info.py 匯入三個名字，讓它們成為 pymethod 對外公開的 API
from pymethod.env_info import EnvInfo, collect_env_info, detect_env_type

# __all__：宣告「這個套件公開哪些名字」
#   `from pymethod import *` 只會匯入這裡列出的名字；也讓編輯器、文件工具知道哪些是公開的
__all__ = ["EnvInfo", "collect_env_info", "detect_env_type"]

# 套件版本號（慣例寫法），可以用 pymethod.__version__ 查詢
# 注意：pip / uv 看的是 pyproject.toml 的 version，這兩個要自己保持一致
__version__ = "0.1.0"
