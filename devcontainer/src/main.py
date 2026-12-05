
# 這個檔案不屬於 pymethod 套件（它在 src/ 底下，不在 src/pymethod/ 裡），只是用來提醒執行方式。

# __name__ 是 Python 自動設定的變數：
#   - 直接執行這個檔案（python src/main.py）時，__name__ 會是 "__main__"
#   - 被別的檔案 import 時，__name__ 會是模組名稱（"main"）
# 所以這個 if 的意思是「只有被直接執行時才跑下面的程式」，被 import 時不會印任何東西
if __name__ == "__main__":
    # 提醒使用者改用 -m：用模組名稱執行，import 才會正確找到已安裝的 pymethod 套件
    print("請使用 `python -m pymethod` 來執行此程式，而不是直接執行此檔案。")
