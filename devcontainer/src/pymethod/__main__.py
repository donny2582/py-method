"""讓套件可以用 `python -m pymethod` 執行。"""

# __main__.py 的作用：
#   套件是一個資料夾，本身不能直接執行。
#   執行 `python -m pymethod` 時，Python 會找到 pymethod 套件，然後執行裡面的 __main__.py。
#   所以這個檔案就是「把套件當程式跑」的入口。

# 從同套件的 cli.py 匯入 main 函式（真正的程式邏輯都在 cli.py，這裡只負責呼叫）
from pymethod.cli import main

# 呼叫 main()，並把它的回傳值當成程式的「結束碼」（exit code）
#   main() 回傳 0 → 程式成功結束
#   回傳其他數字 → 代表發生錯誤（終端機、CI 可以依此判斷成功或失敗）
# raise SystemExit(x) 等同於 sys.exit(x)，但不用另外 import sys
raise SystemExit(main())
