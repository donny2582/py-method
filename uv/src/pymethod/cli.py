"""命令列介面：解析參數、把 EnvInfo 格式化後印出。"""
# 設計重點：這個檔案負責「跟使用者互動」（讀參數、印結果），
#   真正的計算交給 env_info.py。分開之後，兩邊都可以各自測試。

# 讓型別提示（例如 list[str] | None）在舊版 Python 也能用
from __future__ import annotations

import argparse     # Python 內建的命令列參數解析工具（會自動產生 --help 說明）

# 從同套件的 env_info.py 匯入資料類別與收集函式
from pymethod.env_info import EnvInfo, collect_env_info


def format_report(info: EnvInfo) -> str:
    """把 EnvInfo 轉成要印出來的文字（只組字串，不 print，方便測試）。"""
    # 先把固定的幾行放進 list
    lines = [
        f"環境類型    : {info.env_type}",
        f"Python 版本 : {info.python_version}",
        f"執行檔位置  : {info.executable}",
        "套件版本    :",
    ]
    # .items() 會同時取出 dict 的 key（套件名稱）和 value（版本）
    for name, version in info.packages.items():
        # `version or '未安裝'`：version 是 None（沒安裝）時，改顯示「未安裝」
        lines.append(f"  - {name}: {version or '未安裝'}")
    # 用換行符號把每一行接起來，變成一整段文字
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """程式進入點：python -m pymethod 和 pymethod 指令最後都會呼叫這個函式。

    argv：命令列參數。None = 讀實際的命令列（sys.argv）；
          測試時可以直接傳 list，例如 main(["pytest"])，不用真的從終端機輸入。
    回傳值：結束碼，0 代表成功。
    """
    # 建立參數解析器；prog 是 --help 顯示的程式名稱，description 是說明文字
    parser = argparse.ArgumentParser(prog="pymethod", description="顯示目前 Python 環境資訊")

    # 定義一個「位置參數」packages（不用加 -- 開頭，直接寫在指令後面）
    parser.add_argument(
        "packages",                  # 參數名稱，之後用 args.packages 取值
        nargs="*",                   # 可以給 0 個或多個，例如 `pymethod requests pandas`
        default=["requests"],        # 一個都沒給時，預設查 requests
        help="要查詢版本的套件名稱（預設：requests）",   # 顯示在 --help 裡的說明
    )

    # 解析參數：argv 是 None 時，argparse 會自己讀 sys.argv
    args = parser.parse_args(argv)

    # 收集環境資訊 → 格式化成文字 → 印出來
    print(format_report(collect_env_info(args.packages)))

    # 回傳 0 表示成功（由 __main__.py 的 SystemExit 交給作業系統）
    return 0
