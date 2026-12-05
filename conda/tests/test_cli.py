"""測試 cli.py：輸出格式和 main() 函式。"""

# 匯入要測試的函式
from pymethod.cli import format_report, main
# 匯入 EnvInfo，用來手動建立一份「假的」環境資訊
from pymethod.env_info import EnvInfo


def test_format_report_lists_all_fields():
    """format_report 要把 EnvInfo 的每個欄位都放進輸出文字裡。"""
    # 自己建立一份固定的假資料，這樣不管在哪個環境跑，輸入都一樣、結果可預期
    info = EnvInfo(
        python_version="3.12.1",
        executable="/x/python",
        env_type="venv",
        packages={"requests": "2.32.3", "missing": None},   # missing 的版本是 None = 沒安裝
    )
    report = format_report(info)    # format_report 只回傳字串，不 print，所以可以直接檢查

    # `in`：檢查字串裡有沒有包含某段文字
    assert "venv" in report                     # 環境類型有出現
    assert "3.12.1" in report                   # Python 版本有出現
    assert "/x/python" in report                # 執行檔路徑有出現
    assert "requests: 2.32.3" in report         # 有裝的套件顯示版本
    assert "missing: 未安裝" in report          # None 要顯示成「未安裝」


def test_main_prints_report(capsys):
    """main() 要回傳 0，並把報告印到螢幕上。"""
    # capsys：pytest 內建的 fixture，可以「攔截」print 印出的內容，讓測試檢查

    # 直接傳 list 當作命令列參數，等同於在終端機打 `pymethod pytest`
    assert main(["pytest"]) == 0                # 回傳 0 = 成功

    # readouterr() 取出到目前為止被攔截的輸出；.out 是標準輸出（print 的內容）
    out = capsys.readouterr().out
    assert "Python 版本" in out                 # 報告有印出來
    assert "pytest:" in out                     # 有查我們指定的 pytest 套件
